NV ProjectLab - Kibertəhlükəsizlik Tapşırığı
Login Səhifəsinin Təhlükəsizlik Təhlili

Layihə haqqında

Bu layihə sadə bir login sisteminin təhlükəsizlik analizini əhatə edir. İstifadəçi adı və şifrə ilə giriş edən minimal bir veb tətbiq Python və Flask ilə yazılmışdır. Əvvəlcə qəsdən zəif (vulnerable) versiya hazırlanmış, sonra həmin zəifliklər aşkar edilərək düzəldilmiş (secure) versiya yaradılmışdır. Məqsəd real sistemlərə hücum etmək deyil, zəiflikləri anlamaq, riski qiymətləndirmək və düzgün həll yollarını tətbiq etməkdir.

Test mühiti

Əməliyyat sistemi: Windows
Dil və texnologiya: Python 3, Flask, SQLite3
Alətlər: Browser DevTools, VS Code / PyCharm, Python requests kitabxanası (brute-force skripti üçün)
Bütün testlər yalnız lokal mühitdə (127.0.0.1) aparılmışdır. Heç bir icazəsiz sistemdə test edilməyib.

Layihə strukturu

login_vulnerable.py - qəsdən zəif login tətbiqi (port 5000)
login_secure.py - düzəldilmiş, təhlükəsiz versiya (port 5001)
bruteforce.py - brute-force hücumunu simulyasiya edən skript
screenshots - bütün sübut üçün ekran görüntüləri

Aşkar edilən zəifliklər

1. SQL Injection
Risk səviyyəsi: Critical

Təsviri: Zəif versiyada istifadəçi adı və şifrə birbaşa SQL sorğusuna əlavə olunurdu. Bu, hücumçuya sorğunun məntiqini dəyişməyə imkan verirdi.

İstifadəçi adı sahəsinə admin' -- yazıb şifrəni ixtiyari saxlamaqla heç bir şifrə bilmədən admin hesabına giriş etmək mümkün oldu.

![SQL Injection before](screenshots/sqli_before.png)
![SQL Injection after](screenshots/sqli_after.png)

Həll: Parametrləşdirilmiş sorğu (prepared statement) istifadə edildi.

Əvvəl:
query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"

Sonra:
c.execute("SELECT username, password_hash FROM users WHERE username = ?", (username,))

2. Şifrələrin Açıq Şəkildə Saxlanması
Risk səviyyəsi: High

Təsviri: Zəif versiyada bütün şifrələr verilənlər bazasında adi mətn (plaintext) şəklində saxlanılırdı. Baza faylı ələ keçərsə, bütün istifadəçilərin şifrələri açıq görünərdi.

![Plaintext passwords before](screenshots/plaintext_before.png)
![Hashed passwords after](screenshots/plaintext_after.png)

Həll: Werkzeug kitabxanasının generate_password_hash funksiyası ilə şifrələr duzlanmış (salted) hash şəklində saxlanıldı, girişdə isə check_password_hash ilə yoxlanıldı.

Əvvəl:
c.execute("INSERT INTO users (username, password) VALUES ('admin', 'SuperSecret123')")

Sonra:
admin_hash = generate_password_hash('SuperSecret123')
c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ('admin', admin_hash))

3. Cross-Site Scripting (XSS)
Risk səviyyəsi: High

Təsviri: Zəif versiyada istifadəçinin daxil etdiyi mətn heç bir filtrdən keçmədən birbaşa səhifəyə geri yazılırdı (| safe filtri ilə). Bu, hücumçuya zərərli JavaScript kodu işə salmağa imkan verirdi.

İstifadəçi adı sahəsinə <script>alert('XSS')</script> yazıldıqda brauzerdə pop-up pəncərəsi açıldı.

![XSS before](screenshots/xss_before.png)
![XSS after](screenshots/xss_after.png)

Həll: Jinja2 şablonunda | safe filtri silindi, bununla avtomatik HTML ekranlaşdırma (escaping) aktiv oldu.

Əvvəl:
<p style="color: red;">{{ message | safe }}</p>

Sonra:
<p style="color: red;">{{ message }}</p>

4. Verilənlər Bazası Xətalarının İfşası
Risk səviyyəsi: Medium

Təsviri: Zəif versiyada SQL sorğusunda xəta baş verdikdə, texniki xəta mesajı birbaşa istifadəçiyə göstərilirdi. Bu, hücumçuya verilənlər bazasının növü və strukturu haqqında məlumat verirdi.

İstifadəçi adı sahəsinə tək dırnaq işarəsi (') yazıldıqda sqlite3 xəta mesajı ekranda göründü.

![Error disclosure before](screenshots/errordisclosure_before.png)
![Error disclosure after](screenshots/errordisclosure_after.png)

Həll: Parametrləşdirilmiş sorğu sayəsində dırnaq işarəsi adi mətn kimi qəbul olunur və sorğu pozulmur. Əlavə olaraq, mümkün istisna halları ümumi mesajla əvəz edildi.

Əvvəl:
except Exception as e:
    message = f"Verilənlər bazası xətası: {e}"

Sonra:
except Exception:
    message = "Daxili server xətası baş verdi. Daha sonra yenidən cəhd edin."

5. Brute-Force Qorunmasının Olmaması
Risk səviyyəsi: High

Təsviri: Zəif versiyada giriş cəhdlərinin sayı məhdudlaşdırılmırdı. Bu, hücumçuya bir hesaba dəqiqələr ərzində minlərlə şifrə sınamaq imkanı verirdi.

bruteforce.py skripti ilə admin hesabına 8 fərqli şifrə avtomatik sınandı və düzgün şifrə tapıldı.

![Brute-force before](screenshots/bruteforce_before.png)
![Brute-force after - script](screenshots/bruteforce_after_script.png)
![Brute-force after - browser](screenshots/bruteforce_after_browser.png)

Həll: flask-limiter kitabxanası ilə hər IP ünvanı üçün dəqiqədə maksimum 5 giriş cəhdi məhdudiyyəti qoyuldu.

@limiter.limit("5 per minute", methods=["POST"])
def login():
    ...

Brute-force hücumunun qarşısının alınması haqqında düşüncə

Sual: Hücumçu eyni hesaba dəqiqədə 1000 dəfə şifrə yoxlayırsa, bunun qarşısını necə almaq olar, istifadəçi təcrübəsini pozmadan?

Yalnız bir neçə səhv cəhddən sonra hesabı tamamilə bağlamaq yaxşı həll deyil, çünki bu zaman hücumçu qəsdən yanlış şifrə yazaraq başqa istifadəçinin hesabını bloklaya bilər. Ona görə çoxqatlı yanaşma daha effektivdir:

IP və hesab üzrə məhdudiyyət: Hər IP ünvanı üçün dəqiqədə məhdud sayda cəhd icazə verilir (layihədə 5 cəhd/dəqiqə tətbiq olunub).
Artan gecikmə (progressive delay): İlk bir neçə səhv cəhd adi sürətlə baş verir, sonrakı hər səhvdən sonra gözləmə vaxtı artır. Adi istifadəçi bunu hiss etmir, lakin avtomatlaşdırılmış hücum çox yavaşıyır.
Adaptiv CAPTCHA: Şübhəli fəaliyyət aşkar olunanda (məsələn, bir neçə ardıcıl səhv) CAPTCHA aktivləşir, adi istifadəçi isə onu heç görmür.
Bildiriş və 2FA: Hesaba qeyri-adi sayda cəhd olduqda istifadəçiyə bildiriş göndərilir, yeni cihazdan giriş zamanı əlavə təsdiq (2FA) tələb olunur.

Bu layihədə texniki olaraq IP üzrə sadə rate limiting tətbiq olunub, digər üsullar (progressive delay, CAPTCHA, 2FA) tövsiyə şəklində təqdim olunur.

Qeyd

Bu layihədə HTTPS və əlavə təhlükəsizlik başlıqları (security headers) tətbiq olunmayıb, çünki test lokal mühitdə aparılıb. İstehsalat (production) mühitində TLS sertifikatı, cookie-lər üçün Secure və HttpOnly bayraqları, eləcə də Content-Security-Policy başlığı istifadə olunmalıdır.
