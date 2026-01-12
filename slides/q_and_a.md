Soru: Parolalar düz metin mi saklanıyor?
Cevap: Hayır, werkzeug generate_password_hash ile hash'leniyor.

Soru: Oracle ile çalıştırmak mümkün mü?
Cevap: Evet. config.py'de DATABASE_URL'ı Oracle DSN ile ayarlayın; cx_Oracle ve Oracle Instant Client kurun.

Soru: Eş zamanlı kayıt (concurrency) problemi var mı?
Cevap: Basit demo için transaction'lar yeterli; gerçek sistemde optimistic locking gerekebilir.
