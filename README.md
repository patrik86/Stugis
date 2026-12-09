# Stugkoll

Kontrollrum för stugan: värme, inne- och utetemperatur, verkligt elpris och förbrukning månad för månad, med data från Homey Pro.

Öppna: https://patrik86.github.io/stugis/

- Utan databas visar sidan demodata.
- Riktiga värden: Homey skickar mätvärden till Supabase var 5:e minut. Lägg in Supabase-adressen och den publika anon-nyckeln under Inställningar på sidan. Nyckeln sparas bara i din webbläsare.
- Installera som app: Chrome/Edge → installera-ikonen i adressfältet. iPhone: Safari → Dela → Lägg till på hemskärmen.
- Bilderna på stugan och platsen ligger i en låst lagring i Supabase (bucket `stugan`) och hämtas först efter inloggning.
