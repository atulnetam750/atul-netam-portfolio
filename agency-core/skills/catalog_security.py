"""SAST rule skills. Every rule carries a vulnerable sample (must be flagged) and a safe sample (must not)."""
import os
import re

from .core import T, skill

EXT = {"js": (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte"), "html": (".html", ".htm", ".ejs", ".hbs"),
       "py": (".py",), "java": (".java", ".kt", ".scala"), "go": (".go",), "php": (".php",), "rb": (".rb", ".erb"),
       "c": (".c", ".h", ".cpp", ".cc", ".hpp"), "sh": (".sh", ".bash", ".zsh"), "swift": (".swift", ".plist"),
       "android": (".kt", ".java", ".xml", ".gradle"), "docker": ("Dockerfile", ".dockerfile"), "yaml": (".yml", ".yaml"),
       "tf": (".tf",), "any": ("",)}
PEM = "-----BEGIN " + "RSA PRIVATE KEY-----"
# (lang, id, title, severity, cwe, regex, bad sample, good sample)
R = [
 ("js", "eval", "eval() executes arbitrary code", "high", 95, r"\beval\s*\(", "eval(userInput)", "evaluate(userInput)"),
 ("js", "new-function", "new Function() is eval in disguise", "high", 95, r"new\s+Function\s*\(", "const f = new Function('a', body)", "const f = (a) => a"),
 ("js", "innerhtml", "innerHTML assignment can cause XSS", "high", 79, r"\.innerHTML\s*\+?=", "el.innerHTML = name", "el.textContent = name"),
 ("js", "outerhtml", "outerHTML assignment can cause XSS", "high", 79, r"\.outerHTML\s*=", "el.outerHTML = x", "el.replaceWith(node)"),
 ("js", "document-write", "document.write can cause XSS", "medium", 79, r"document\.write(ln)?\s*\(", "document.write(x)", "el.append(x)"),
 ("js", "insert-adjacent-html", "insertAdjacentHTML can cause XSS", "medium", 79, r"\.insertAdjacentHTML\s*\(", "el.insertAdjacentHTML('beforeend', x)", "el.insertAdjacentText('beforeend', x)"),
 ("js", "react-dangerous-html", "dangerouslySetInnerHTML bypasses escaping", "high", 79, r"dangerouslySetInnerHTML", "<div dangerouslySetInnerHTML={{__html: x}} />", "<div>{x}</div>"),
 ("js", "settimeout-string", "setTimeout with a string evaluates code", "medium", 95, r"set(Timeout|Interval)\s*\(\s*[\"'`]", "setTimeout('doIt()', 10)", "setTimeout(doIt, 10)"),
 ("js", "exec-concat", "Shell command built by concatenation", "critical", 78, r"\bexec(Sync)?\s*\([^)]*(\+|\$\{)", "exec('ls ' + dir)", "execFile('ls', [dir])"),
 ("js", "math-random", "Math.random is not cryptographically secure", "low", 338, r"Math\.random\s*\(\s*\)", "const t = Math.random()", "crypto.getRandomValues(a)"),
 ("js", "token-in-localstorage", "Auth token stored in localStorage", "medium", 922, r"localStorage\.setItem\s*\(\s*[\"'](token|jwt|auth|password|secret)", "localStorage.setItem('token', t)", "localStorage.setItem('theme', t)"),
 ("js", "http-fetch", "Cleartext http:// request", "medium", 319, r"(fetch|axios(\.\w+)?)\s*\(\s*[\"']http://(?!localhost|127\.0\.0\.1)", "fetch('http://api.example.com')", "fetch('https://api.example.com')"),
 ("js", "tls-verify-off", "TLS certificate verification disabled", "high", 295, r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*[\"']?0", "{ rejectUnauthorized: false }", "{ rejectUnauthorized: true }"),
 ("js", "cors-wildcard", "CORS allows any origin", "medium", 942, r"origin\s*:\s*[\"']\*[\"']|Access-Control-Allow-Origin[\"']?\s*[:,]\s*[\"']\*", "cors({ origin: '*' })", "cors({ origin: 'https://app.example.com' })"),
 ("js", "jwt-ignore-expiry", "JWT expiry ignored", "high", 613, r"ignoreExpiration\s*:\s*true", "jwt.verify(t, k, { ignoreExpiration: true })", "jwt.verify(t, k)"),
 ("js", "hardcoded-secret", "Hardcoded credential", "high", 798, r"(?i)\b(password|secret|api_?key|token)\b\s*[:=]\s*[\"'][^\"']{8,}[\"']", "const password = 'hunter2hunter2'", "const password = process.env.PASSWORD"),
 ("js", "postmessage-star", "postMessage to any origin", "medium", 345, r"postMessage\s*\([^)]*,\s*[\"']\*[\"']", "w.postMessage(d, '*')", "w.postMessage(d, 'https://a.example.com')"),
 ("js", "sql-concat", "SQL built by string concatenation", "critical", 89, r"(?i)(query|execute)\s*\(\s*[\"'`][^\"'`]*(select|insert|update|delete)[^\"'`]*[\"'`]\s*\+", "db.query('SELECT * FROM t WHERE id=' + id)", "db.query('SELECT * FROM t WHERE id=?', [id])"),
 ("js", "sql-template", "SQL built with template interpolation", "critical", 89, r"(?i)(query|execute)\s*\(\s*`[^`]*(select|insert|update|delete)[^`]*\$\{", "db.query(`SELECT * FROM t WHERE id=${id}`)", "db.query('SELECT * FROM t WHERE id=$1', [id])"),
 ("js", "proto-pollution", "__proto__ access (prototype pollution vector)", "medium", 1321, r"__proto__", "obj.__proto__.x = 1", "Object.create(null)"),
 ("js", "regexp-user-input", "RegExp built from user input (ReDoS)", "medium", 1333, r"new\s+RegExp\s*\(\s*(req|request|params|query|body|input)", "new RegExp(req.query.q)", "new RegExp('^[a-z]+$')"),
 ("js", "open-redirect", "Redirect to user-controlled URL", "medium", 601, r"redirect\s*\(\s*req\.(query|params|body)", "res.redirect(req.query.next)", "res.redirect('/home')"),
 ("js", "child-process-shell", "spawn/exec with shell:true", "high", 78, r"shell\s*:\s*true", "spawn(cmd, args, { shell: true })", "spawn(cmd, args)"),
 ("js", "disable-csp-helmet", "Helmet CSP explicitly disabled", "medium", 693, r"contentSecurityPolicy\s*:\s*false", "helmet({ contentSecurityPolicy: false })", "helmet()"),
 ("js", "cookie-insecure", "Cookie without secure/httpOnly flags", "medium", 614, r"(httpOnly|secure)\s*:\s*false", "cookie: { secure: false }", "cookie: { secure: true }"),
 ("html", "blank-no-noopener", "target=_blank without rel=noopener", "low", 1022, r"target\s*=\s*[\"']_blank[\"'](?![^>]*noopener)", "<a href='x' target='_blank'>x</a>", "<a href='x' target='_blank' rel='noopener noreferrer'>x</a>"),
 ("html", "inline-handler", "Inline event handler (blocks strict CSP)", "low", 79, r"\son(click|load|error|mouseover|submit)\s*=\s*[\"']", "<button onclick='go()'>", "<button id='go'>"),
 ("html", "http-script", "Script loaded over http://", "high", 319, r"<script[^>]+src\s*=\s*[\"']http://", "<script src='http://cdn.example.com/a.js'>", "<script src='/a.js'>"),
 ("html", "iframe-no-sandbox", "iframe without sandbox", "low", 1021, r"<iframe(?![^>]*sandbox)", "<iframe src='x'></iframe>", "<iframe src='x' sandbox></iframe>"),
 ("html", "no-sri", "External script without integrity", "low", 353, r"<script[^>]+src\s*=\s*[\"']https://(?![^>]*integrity)[^>]*>", "<script src='https://cdn.example.com/a.js'></script>", "<script src='/a.js'></script>"),
 ("html", "form-http-action", "Form posts over http://", "high", 319, r"<form[^>]+action\s*=\s*[\"']http://", "<form action='http://x.com/p'>", "<form action='/p'>"),
 ("html", "password-autocomplete-off", "Password field blocks password managers", "low", 521, r"type\s*=\s*[\"']password[\"'][^>]*autocomplete\s*=\s*[\"']off", "<input type='password' autocomplete='off'>", "<input type='password' autocomplete='current-password'>"),
 ("py", "eval-exec", "eval/exec executes arbitrary code", "high", 95, r"\b(eval|exec)\s*\(", "eval(data)", "ast.literal_eval(data)"),
 ("py", "pickle", "pickle deserialisation of untrusted data", "high", 502, r"\bpickle\.loads?\s*\(", "pickle.loads(blob)", "json.loads(blob)"),
 ("py", "yaml-load", "yaml.load without SafeLoader", "high", 502, r"\byaml\.load\s*\((?![^)]*Safe)", "yaml.load(f)", "yaml.safe_load(f)"),
 ("py", "subprocess-shell", "subprocess with shell=True", "high", 78, r"subprocess\.\w+\([^)]*shell\s*=\s*True", "subprocess.run(cmd, shell=True)", "subprocess.run(['ls', d])"),
 ("py", "os-system", "os.system/popen runs a shell", "high", 78, r"\bos\.(system|popen)\s*\(", "os.system('ls ' + d)", "subprocess.run(['ls', d])"),
 ("py", "weak-hash", "MD5/SHA1 are broken for security", "medium", 327, r"hashlib\.(md5|sha1)\s*\(", "hashlib.md5(p)", "hashlib.sha256(p)"),
 ("py", "random-secret", "random module is not secure", "low", 338, r"\brandom\.(random|randint|choice|randrange)\s*\(", "t = random.randint(0, 9)", "t = secrets.randbelow(10)"),
 ("py", "requests-verify-false", "TLS verification disabled", "high", 295, r"verify\s*=\s*False", "requests.get(u, verify=False)", "requests.get(u)"),
 ("py", "flask-debug", "Debug mode enabled", "high", 489, r"\.run\s*\([^)]*debug\s*=\s*True|^\s*DEBUG\s*=\s*True", "app.run(debug=True)", "app.run()"),
 ("py", "sql-format", "SQL built with formatting", "critical", 89, r"(?i)execute\w*\s*\(\s*(f[\"']|[\"'][^\"']*(select|insert|update|delete)[^\"']*[\"']\s*(%|\.format|\+))", "cur.execute(f'SELECT * FROM t WHERE id={i}')", "cur.execute('SELECT * FROM t WHERE id=%s', (i,))"),
 ("py", "mktemp", "tempfile.mktemp is racy", "medium", 377, r"tempfile\.mktemp\s*\(", "p = tempfile.mktemp()", "p = tempfile.mkstemp()"),
 ("py", "jinja-autoescape-off", "Jinja autoescape disabled", "high", 79, r"autoescape\s*=\s*False", "Environment(autoescape=False)", "Environment(autoescape=True)"),
 ("py", "mark-safe", "mark_safe/Markup bypasses escaping", "medium", 79, r"\b(mark_safe|Markup)\s*\(", "mark_safe(user_html)", "escape(user_html)"),
 ("py", "hardcoded-password", "Hardcoded credential", "high", 798, r"(?i)\b(password|secret|token|api_key)\s*=\s*[\"'][^\"']{8,}[\"']", "password = 'hunter2hunter2'", "password = os.environ['PASSWORD']"),
 ("py", "bind-all", "Binds to all interfaces", "low", 668, r"[\"']0\.0\.0\.0[\"']", "app.run(host='0.0.0.0')", "app.run(host='127.0.0.1')"),
 ("py", "except-pass", "Silent exception swallowing", "low", 390, r"except(\s+[\w.]+)?\s*:\s*pass", "except Exception: pass", "except Exception as e: log(e)"),
 ("py", "tar-extractall", "extractall can write outside the target (path traversal)", "high", 22, r"\.extractall\s*\(", "tar.extractall(d)", "tar.extract(member, d)"),
 ("py", "unverified-ssl", "Unverified SSL context", "high", 295, r"_create_unverified_context", "ssl._create_unverified_context()", "ssl.create_default_context()"),
 ("py", "marshal", "marshal deserialisation", "high", 502, r"\bmarshal\.loads?\s*\(", "marshal.loads(b)", "json.loads(b)"),
 ("py", "csrf-exempt", "CSRF protection disabled", "medium", 352, r"csrf_exempt", "@csrf_exempt", "@require_POST"),
 ("py", "assert-auth", "assert used for access control (removed with -O)", "medium", 617, r"assert\s+[\w.]*(is_admin|authenticated|is_staff|has_perm)", "assert user.is_admin", "if not user.is_admin: raise PermissionError"),
 ("py", "xml-etree", "xml.etree parsing of untrusted XML (use defusedxml)", "low", 611, r"xml\.etree\.ElementTree\.(parse|fromstring)", "xml.etree.ElementTree.fromstring(s)", "defusedxml.ElementTree.fromstring(s)"),
 ("java", "runtime-exec", "Runtime.exec command injection", "high", 78, r"Runtime\.getRuntime\(\)\.exec\s*\(", "Runtime.getRuntime().exec(cmd)", "new ProcessBuilder(list).start()"),
 ("java", "weak-digest", "MD5/SHA-1 MessageDigest", "medium", 327, r"MessageDigest\.getInstance\s*\(\s*\"(MD5|SHA-?1)\"", "MessageDigest.getInstance(\"MD5\")", "MessageDigest.getInstance(\"SHA-256\")"),
 ("java", "ecb-mode", "ECB cipher mode", "high", 327, r"Cipher\.getInstance\s*\(\s*\"[^\"]*ECB", "Cipher.getInstance(\"AES/ECB/PKCS5Padding\")", "Cipher.getInstance(\"AES/GCM/NoPadding\")"),
 ("java", "util-random", "java.util.Random is predictable", "low", 338, r"new\s+Random\s*\(", "new Random()", "new SecureRandom()"),
 ("java", "sql-concat", "SQL built by concatenation", "critical", 89, r"(executeQuery|executeUpdate|prepareStatement|createStatement)\s*\(\s*\"[^\"]*\"\s*\+", "st.executeQuery(\"SELECT * FROM t WHERE id=\" + id)", "ps = c.prepareStatement(\"SELECT * FROM t WHERE id=?\")"),
 ("java", "object-input-stream", "Java deserialisation", "high", 502, r"new\s+ObjectInputStream\s*\(", "new ObjectInputStream(in)", "mapper.readValue(in, T.class)"),
 ("java", "xxe-factory", "XML factory may allow XXE", "medium", 611, r"DocumentBuilderFactory\.newInstance\s*\(", "DocumentBuilderFactory.newInstance()", "SafeXml.builder()"),
 ("java", "trust-all-hostnames", "Hostname verification disabled", "high", 297, r"ALLOW_ALL_HOSTNAME_VERIFIER|verify\s*\([^)]*\)\s*\{\s*return\s+true", "setHostnameVerifier(ALLOW_ALL_HOSTNAME_VERIFIER)", "setHostnameVerifier(DEFAULT)"),
 ("java", "print-stack-trace", "printStackTrace may leak internals", "low", 209, r"\.printStackTrace\s*\(", "e.printStackTrace()", "log.error(\"failed\", e)"),
 ("java", "hardcoded-password", "Hardcoded credential", "high", 798, r"(?i)(password|secret)\s*=\s*\"[^\"]{8,}\"", "String password = \"hunter2hunter2\";", "String password = System.getenv(\"PW\");"),
 ("go", "exec-sh-c", "exec.Command with sh -c", "high", 78, r"exec\.Command\s*\(\s*\"(sh|bash)\"\s*,\s*\"-c\"", "exec.Command(\"sh\", \"-c\", cmd)", "exec.Command(\"ls\", dir)"),
 ("go", "insecure-skip-verify", "TLS verification disabled", "high", 295, r"InsecureSkipVerify\s*:\s*true", "tls.Config{InsecureSkipVerify: true}", "tls.Config{}"),
 ("go", "weak-hash", "md5/sha1 usage", "medium", 327, r"\b(md5|sha1)\.(New|Sum)\s*\(", "md5.Sum(b)", "sha256.Sum256(b)"),
 ("go", "math-rand", "math/rand is predictable", "low", 338, r"\"math/rand\"", "import \"math/rand\"", "import \"crypto/rand\""),
 ("go", "sql-concat", "SQL built by concatenation/Sprintf", "critical", 89, r"(Query|Exec|QueryRow)\s*\(\s*(\"[^\"]*\"\s*\+|fmt\.Sprintf)", "db.Query(\"SELECT * FROM t WHERE id=\" + id)", "db.Query(\"SELECT * FROM t WHERE id=$1\", id)"),
 ("go", "listen-plain-http", "Serving plain HTTP", "low", 319, r"http\.ListenAndServe\s*\(", "http.ListenAndServe(\":80\", nil)", "http.ListenAndServeTLS(\":443\", c, k, nil)"),
 ("go", "template-html", "template.HTML bypasses escaping", "medium", 79, r"template\.HTML\s*\(", "template.HTML(userInput)", "userInput"),
 ("go", "chmod-777", "World-writable permissions", "medium", 732, r"0777", "os.Chmod(p, 0777)", "os.Chmod(p, 0600)"),
 ("php", "eval", "eval() executes arbitrary code", "high", 95, r"\beval\s*\(", "eval($code);", "evaluate($code);"),
 ("php", "shell-exec-var", "Shell function with variable", "critical", 78, r"\b(system|exec|shell_exec|passthru|popen|proc_open)\s*\(\s*\$", "system($cmd);", "escapeshellarg($cmd);"),
 ("php", "unserialize", "unserialize on untrusted data", "high", 502, r"\bunserialize\s*\(", "unserialize($d);", "json_decode($d);"),
 ("php", "sql-superglobal", "SQL with request data", "critical", 89, r"(mysql_query|mysqli_query|->query)\s*\([^)]*\$_(GET|POST|REQUEST)", "$db->query(\"SELECT * FROM t WHERE id=\" . $_GET['id']);", "$st = $db->prepare('SELECT * FROM t WHERE id=?');"),
 ("php", "include-user", "File inclusion from request data", "critical", 98, r"\b(include|require)(_once)?\s*\(?\s*\$_(GET|POST|REQUEST)", "include($_GET['page']);", "include 'home.php';"),
 ("php", "echo-superglobal", "Reflected output of request data (XSS)", "high", 79, r"echo\s+[^;]*\$_(GET|POST|REQUEST)", "echo $_GET['q'];", "echo htmlspecialchars($q);"),
 ("php", "md5-sha1", "md5/sha1 for hashing", "medium", 327, r"\b(md5|sha1)\s*\(", "md5($p)", "password_hash($p, PASSWORD_DEFAULT)"),
 ("php", "extract-superglobal", "extract() on request data", "high", 621, r"\bextract\s*\(\s*\$_(GET|POST|REQUEST)", "extract($_POST);", "$name = $_POST['name'];"),
 ("php", "phpinfo", "phpinfo() exposes configuration", "medium", 200, r"\bphpinfo\s*\(", "phpinfo();", "// removed"),
 ("rb", "eval", "eval executes arbitrary code", "high", 95, r"\beval\s*\(", "eval(code)", "evaluate(code)"),
 ("rb", "system-interp", "Shell command with interpolation", "critical", 78, r"\b(system|exec)\s*\(?\s*[\"'][^\"']*#\{", "system(\"ls #{dir}\")", "system('ls', dir)"),
 ("rb", "marshal-load", "Marshal.load on untrusted data", "high", 502, r"Marshal\.load", "Marshal.load(d)", "JSON.parse(d)"),
 ("rb", "yaml-load", "YAML.load is unsafe", "high", 502, r"YAML\.load\s*\(", "YAML.load(s)", "YAML.safe_load(s)"),
 ("rb", "html-safe", "html_safe/raw bypass escaping", "medium", 79, r"\.html_safe|\braw\s*\(", "x.html_safe", "h(x)"),
 ("rb", "where-interp", "SQL built with interpolation", "critical", 89, r"where\s*\(\s*\"[^\"]*#\{", "User.where(\"name = '#{n}'\")", "User.where(name: n)"),
 ("rb", "send-params", "send with user-controlled method", "high", 94, r"\.send\s*\(\s*params", "obj.send(params[:m])", "obj.public_send(:fixed)"),
 ("c", "gets", "gets() cannot be used safely", "critical", 242, r"\bgets\s*\(", "gets(buf);", "fgets(buf, n, stdin);"),
 ("c", "strcpy", "strcpy has no bounds check", "high", 120, r"\bstrcpy\s*\(", "strcpy(d, s);", "strlcpy(d, s, n);"),
 ("c", "strcat", "strcat has no bounds check", "high", 120, r"\bstrcat\s*\(", "strcat(d, s);", "strlcat(d, s, n);"),
 ("c", "sprintf", "sprintf has no bounds check", "high", 120, r"\bsprintf\s*\(", "sprintf(b, \"%s\", s);", "snprintf(b, n, \"%s\", s);"),
 ("c", "scanf-s", "scanf %s without width", "high", 120, r"scanf\s*\(\s*\"[^\"]*%s", "scanf(\"%s\", b);", "scanf(\"%63s\", b);"),
 ("c", "system", "system() runs a shell", "high", 78, r"\bsystem\s*\(", "system(cmd);", "execv(path, argv);"),
 ("c", "rand", "rand() is predictable", "low", 338, r"\brand\s*\(\s*\)", "int x = rand();", "arc4random_uniform(10);"),
 ("c", "format-string", "printf with non-literal format", "high", 134, r"\bprintf\s*\(\s*[a-zA-Z_]\w*\s*\)", "printf(msg);", "printf(\"%s\", msg);"),
 ("sh", "curl-pipe-sh", "Piping a download into a shell", "high", 494, r"(curl|wget)[^|\n]*\|\s*(sudo\s+)?(ba)?sh", "curl -s https://x.sh | sh", "curl -s https://x.sh -o x.sh && sha256sum -c x.sum"),
 ("sh", "eval", "eval in shell", "high", 78, r"\beval\s+", "eval $cmd", "\"$cmd\""),
 ("sh", "chmod-777", "World-writable permissions", "medium", 732, r"chmod\s+(-R\s+)?777", "chmod 777 f", "chmod 640 f"),
 ("sh", "rm-unquoted-var", "rm -rf on an unquoted variable", "high", 73, r"rm\s+-rf?\s+\$\w+", "rm -rf $DIR", "rm -rf -- \"${DIR:?}\""),
 ("sh", "curl-insecure", "curl with TLS verification disabled", "high", 295, r"curl\b[^\n]*(--insecure|\s-k\b)", "curl -k https://x", "curl https://x"),
 ("sh", "curl-http", "curl over plain http", "low", 319, r"curl\s+[^\n]*http://(?!localhost|127\.0\.0\.1)", "curl http://x.com", "curl https://x.com"),
 ("swift", "ats-disabled", "App Transport Security disabled", "high", 319, r"NSAllowsArbitraryLoads", "<key>NSAllowsArbitraryLoads</key>", "<key>NSAppTransportSecurity</key>"),
 ("swift", "userdefaults-secret", "Secret stored in UserDefaults", "high", 312, r"UserDefaults[^\n]*(?i:password|token|secret)", "UserDefaults.standard.set(password, forKey: \"password\")", "Keychain.save(password)"),
 ("swift", "http-url", "Cleartext URL", "medium", 319, r"URL\s*\(\s*string:\s*\"http://", "URL(string: \"http://a.com\")", "URL(string: \"https://a.com\")"),
 ("swift", "keychain-always", "Keychain item always accessible", "medium", 311, r"kSecAttrAccessibleAlways", "kSecAttrAccessibleAlways", "kSecAttrAccessibleWhenUnlocked"),
 ("android", "cleartext-traffic", "Cleartext traffic allowed", "high", 319, r"usesCleartextTraffic\s*=\s*\"true\"", "android:usesCleartextTraffic=\"true\"", "android:usesCleartextTraffic=\"false\""),
 ("android", "debuggable", "App is debuggable", "high", 489, r"android:debuggable\s*=\s*\"true\"", "android:debuggable=\"true\"", "android:debuggable=\"false\""),
 ("android", "allow-backup", "Backups allowed (data exposure)", "medium", 530, r"android:allowBackup\s*=\s*\"true\"", "android:allowBackup=\"true\"", "android:allowBackup=\"false\""),
 ("android", "world-readable", "World-readable/writable file mode", "high", 732, r"MODE_WORLD_(READABLE|WRITEABLE)", "openFileOutput(n, MODE_WORLD_READABLE)", "openFileOutput(n, MODE_PRIVATE)"),
 ("android", "js-enabled", "WebView JavaScript enabled", "low", 79, r"setJavaScriptEnabled\s*\(\s*true", "s.setJavaScriptEnabled(true)", "s.setJavaScriptEnabled(false)"),
 ("android", "js-interface", "addJavascriptInterface exposes native code", "high", 749, r"addJavascriptInterface", "wv.addJavascriptInterface(o, \"a\")", "wv.loadUrl(u)"),
 ("android", "log-secret", "Secret written to logs", "medium", 532, r"Log\.[dviwe]\s*\([^)]*(?i:password|token|secret)", "Log.d(TAG, \"token=\" + token)", "Log.d(TAG, \"signed in\")"),
 ("docker", "latest-tag", "Unpinned :latest base image", "medium", 1104, r"^\s*FROM\s+\S+:latest\b", "FROM node:latest", "FROM node:20.11.1-alpine"),
 ("docker", "run-as-root", "Container runs as root", "medium", 250, r"^\s*USER\s+root\s*$", "USER root", "USER app"),
 ("docker", "add-remote", "ADD from a URL", "medium", 494, r"^\s*ADD\s+https?://", "ADD https://x.com/a.tgz /a", "COPY a.tgz /a"),
 ("docker", "env-secret", "Secret baked into image ENV", "high", 798, r"^\s*ENV\s+\w*(PASSWORD|SECRET|TOKEN|KEY)\w*[= ]\s*\S+", "ENV API_KEY=abc123", "ENV NODE_ENV=production"),
 ("docker", "expose-ssh", "SSH port exposed", "medium", 284, r"^\s*EXPOSE\s+22\b", "EXPOSE 22", "EXPOSE 8080"),
 ("docker", "run-sudo", "sudo inside Dockerfile", "low", 250, r"^\s*RUN\s+sudo\b", "RUN sudo apt-get update", "RUN apt-get update"),
 ("docker", "apt-recommends", "apt-get install without --no-install-recommends", "low", 1104, r"apt-get\s+install(?![^\n]*--no-install-recommends)", "RUN apt-get install -y curl", "RUN apt-get install -y --no-install-recommends curl"),
 ("yaml", "gha-pull-request-target", "pull_request_target runs with secrets on PRs", "high", 829, r"pull_request_target", "on: pull_request_target", "on: pull_request"),
 ("yaml", "gha-expression-injection", "Untrusted GitHub context in a run script", "critical", 94, r"\$\{\{\s*github\.event\.(issue|pull_request|comment|review|head_commit)\.[\w.]*(title|body|message|name|ref)\s*\}\}", "run: echo ${{ github.event.issue.title }}", "run: echo \"$TITLE\""),
 ("yaml", "gha-write-all", "Workflow requests write-all permissions", "high", 250, r"permissions:\s*write-all", "permissions: write-all", "permissions: read-all"),
 ("yaml", "gha-unpinned-action", "Action pinned to a moving branch", "medium", 829, r"uses:\s*[\w.-]+/[\w./-]+@(main|master)\b", "uses: a/b@main", "uses: a/b@v4"),
 ("yaml", "gha-secrets-inherit", "secrets: inherit passes every secret", "medium", 250, r"secrets:\s*inherit", "secrets: inherit", "secrets:\n  KEY: ${{ secrets.KEY }}"),
 ("yaml", "gha-unsecure-commands", "Unsecure workflow commands enabled", "high", 94, r"ACTIONS_ALLOW_UNSECURE_COMMANDS|::set-env\b", "ACTIONS_ALLOW_UNSECURE_COMMANDS: true", "echo x >> $GITHUB_ENV"),
 ("tf", "open-cidr", "Security group open to the world", "high", 284, r"cidr_blocks\s*=\s*\[\s*\"0\.0\.0\.0/0\"", "cidr_blocks = [\"0.0.0.0/0\"]", "cidr_blocks = [\"10.0.0.0/8\"]"),
 ("tf", "public-bucket", "Public ACL on a bucket", "high", 284, r"acl\s*=\s*\"public-read", "acl = \"public-read\"", "acl = \"private\""),
 ("tf", "public-db", "Database publicly accessible", "high", 284, r"publicly_accessible\s*=\s*true", "publicly_accessible = true", "publicly_accessible = false"),
 ("tf", "no-encryption", "Storage encryption disabled", "high", 311, r"(encrypted|storage_encrypted)\s*=\s*false", "storage_encrypted = false", "storage_encrypted = true"),
 ("tf", "hardcoded-key", "Hardcoded cloud key", "critical", 798, r"(access_key|secret_key)\s*=\s*\"[A-Za-z0-9/+=]{16,}\"", "secret_key = \"abcdefghijklmnop1234\"", "secret_key = var.secret_key"),
 ("any", "private-key", "Private key material in source", "critical", 321, r"-----BEGIN [A-Z ]*PRIVATE KEY-----", PEM, "// keys live in a secret manager"),
]


def _files(path, lang):
    exts = EXT[lang]
    if os.path.isfile(path):
        yield path
        return
    for root, dirs, fs in os.walk(path):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", "dist", "build")]
        for f in fs:
            if lang == "any" or any(f.endswith(e) or f == e for e in exts if e):
                yield os.path.join(root, f)


def scan_text_or_path(t, rules, lang):
    t = t.strip("\n")
    findings, srcs = [], []
    if "\n" not in t and len(t) < 400 and os.path.exists(t.strip()):
        for f in _files(t.strip(), lang):
            try:
                srcs.append((f, open(f, encoding="utf-8", errors="ignore").read()))
            except OSError:
                pass
    else:
        srcs.append(("input", t))
    for name, text in srcs:
        for rid, title, sev, cwe, cre in rules:
            for m in cre.finditer(text):
                findings.append("%s:%d [%s] %s (CWE-%d) rule=%s" % (name, text.count("\n", 0, m.start()) + 1, sev, title, cwe, rid))
    if not findings:
        return "no findings"
    return "%d finding%s\n%s" % (len(findings), "" if len(findings) == 1 else "s", "\n".join(findings))


BYLANG = {}
for lang, rid, title, sev, cwe, rx, bad, good in R:
    cre = re.compile(rx, re.M)
    BYLANG.setdefault(lang, []).append((rid, title, sev, cwe, cre))
    skill("sast-%s-%s" % (lang, rid), "security", "[%s] %s" % (lang, title), "Detects: %s (CWE-%d, %s)." % (title, cwe, sev),
          (lambda t, a, rule=(rid, title, sev, cwe, cre), lang=lang: scan_text_or_path(t, [rule], lang)),
          [T(bad, "1 finding", mode="contains"), T(good, "no findings")], ["sast", lang, "cwe-%d" % cwe, sev], inputs="code text or a file/folder path")

for lang, rules in BYLANG.items():
    if lang == "any":
        continue
    sample = [r for r in R if r[0] == lang][0][6]
    skill("sast-%s-all" % lang, "security", "[%s] run all %d rules" % (lang, len(rules)), "Scan code or a path with every %s rule." % lang,
          (lambda t, a, rules=rules, lang=lang: scan_text_or_path(t, rules, lang)), [T(sample, "finding", mode="contains")], ["sast", lang, "all"], inputs="code text or path")
ALL = [x for v in BYLANG.values() for x in v]
skill("sast-scan-all", "security", "Scan with ALL rules (every language)", "Run the whole rule library over a path or text.",
      lambda t, a: scan_text_or_path(t, ALL, "any"), [T("eval(x)", "finding", mode="contains"), T("hello", "no findings")], ["sast", "all"], inputs="code text or path")
