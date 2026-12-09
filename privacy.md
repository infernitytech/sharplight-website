---
title: Datenschutzerklärung / Privacy policy
permalink: /privacy/
lead: Stand / last updated December 2026. Deutsch, English below.
---
{%- comment -%}Rules for this page (#1736): every change that adds a data flow to the site (form, script, embed, analytics,
new host) updates both languages here in the same change. The source of truth for what we do with marketing and website
data is sharplight-server docs/marketing/gdpr-marketing.md.
Google Analytics (#2602): the "Webanalyse" / "Web analytics" sections show only when _config.yml analytics.ga_id is set;
without it the page keeps saying "no cookies, no tracking", which is then true.{%- endcomment -%}
{%- assign ga = site.analytics.ga_id | strip -%}
{%- assign ga_months = site.analytics.retention_months | default: 14 -%}
## Datenschutzerklärung

### Verantwortlicher

Infernity Technologies GmbH, Hohe Warte 34/1/3, 1190 Wien, Österreich, [{{ site.contact_email }}](mailto:{{ site.contact_email }}) (siehe [Impressum]({{ '/imprint/' | relative_url }})). Für alle Fragen zum Datenschutz erreichen Sie uns unter dieser Adresse.

### Aufruf dieser Website

Diese Website ist eine statische Website und wird über GitHub Pages bereitgestellt (GitHub, Inc., USA). Beim Aufruf verarbeitet GitHub technisch notwendige Daten, insbesondere Ihre IP-Adresse, Datum und Uhrzeit, die aufgerufene Seite und die Browserkennung, in Server-Logs, um die Seiten auszuliefern und die Sicherheit des Dienstes zu gewährleisten. Rechtsgrundlage ist unser berechtigtes Interesse an einer sicheren und funktionsfähigen Website (Art. 6 Abs. 1 lit. f DSGVO). Wir selbst erhalten keine dieser Logs. GitHub ist nach dem EU-US Data Privacy Framework zertifiziert (Angemessenheitsbeschluss, Art. 45 DSGVO). Details: [Datenschutzerklärung von GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

{% if ga != "" -%}
### Cookies und Webanalyse (Google Analytics) {#webanalyse}

Nur wenn Sie im Cookie-Hinweis auf „Accept“ klicken, verwenden wir Google Analytics 4, einen Webanalysedienst der Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland („Google“). Vorher wird keine Verbindung zu Google aufgebaut und kein Cookie gesetzt. Damit zählen wir, welche Seiten aufgerufen und welche Downloads angeklickt werden, um die Website und unsere Produkte zu verbessern.

- **Verarbeitete Daten:** eine zufällige Kennung (Cookies `_ga` und `_ga_<ID>`, Laufzeit bis zu 2 Jahre), aufgerufene Seiten und Verweisquelle, Datum und Uhrzeit, Browser, Betriebssystem, Bildschirmgröße und Spracheinstellung, ungefährer Standort (Land, Region, Stadt; aus Ihrer IP-Adresse abgeleitet, die Google für Nutzer in der EU nach eigenen Angaben nicht speichert), bei Downloads die angeklickte Datei, Plattform und Version und beim Kopieren eines Installationsbefehls dieser Befehl.
- **Nicht aktiviert:** Google Signals, Werbefunktionen und personalisierte Werbung; wir führen die Daten nicht mit anderen Daten über Sie zusammen.
- **Rechtsgrundlage:** Ihre Einwilligung (Art. 6 Abs. 1 lit. a DSGVO, § 165 Abs. 3 TKG 2021).
- **Empfänger und Drittland:** Google als Auftragsverarbeiter; Daten können an Google LLC in die USA übermittelt werden. Google LLC ist nach dem EU-US Data Privacy Framework zertifiziert (Angemessenheitsbeschluss, Art. 45 DSGVO). Details: [Datenschutzerklärung von Google](https://policies.google.com/privacy).
- **Speicherdauer:** Ereignisdaten werden nach {{ ga_months }} Monaten gelöscht; die Cookies laufen nach spätestens 2 Jahren ab.
- **Widerruf:** Über „Cookie settings“ unten auf jeder Seite können Sie Ihre Einwilligung jederzeit mit Wirkung für die Zukunft widerrufen; dann werden keine Daten mehr gesendet und die Analyse-Cookies gelöscht. Ihre Wahl speichern wir nur lokal in Ihrem Browser (localStorage, Schlüssel `sl-consent`) und fragen nach 12 Monaten erneut. Ein Global-Privacy-Control-Signal Ihres Browsers werten wir als Ablehnung.

Darüber hinaus setzen wir keine Cookies, keine Werbe- oder Tracking-Dienste, keine Social-Media-Plugins und keine eingebetteten Inhalte Dritter (Videos, Karten, Beiträge) ein. Schriften, Skripte und der Suchindex der Dokumentation werden von dieser Website selbst ausgeliefert; es werden keine Drittanbieter-CDNs oder -Schriften geladen.
{%- else -%}
### Keine Cookies, kein Tracking

Wir setzen keine Cookies, keine Analyse-, Werbe- oder Tracking-Dienste, keine Social-Media-Plugins und keine eingebetteten Inhalte Dritter (Videos, Karten, Beiträge) ein. Schriften, Skripte und der Suchindex der Dokumentation werden von dieser Website selbst ausgeliefert; es werden keine Drittanbieter-CDNs oder -Schriften geladen.
{%- endif %}

Ihre Wahl des hellen oder dunklen Designs wird nur lokal in Ihrem Browser gespeichert (localStorage, Schlüssel `sl-theme`) und nie übertragen. Sie können diesen Eintrag jederzeit über die Browsereinstellungen löschen.

### Funktionen, die nur in Ihrem Browser laufen

- **Download-Seite:** Ihr Betriebssystem und Ihre Prozessorarchitektur werden im Browser erkannt, um den passenden Download vorzuschlagen; nichts davon wird gesendet{% if ga != "" %} (nur mit Ihrer Einwilligung zur Webanalyse zählen wir, welchen Download Sie anklicken){% endif %}. Die Versionsangaben sind Teil der Seite.
- **Suche, Modellliste:** Suchbegriffe und Filter werden im Browser ausgewertet und höchstens in die Adresszeile (URL) geschrieben, damit Sie Links teilen können.
- **Lizenz-Rechner (Seite „Sharplight Server“):** Die Berechnung erfolgt in Ihrem Browser. Ein Klick auf „Angebot anfragen“ öffnet nur Ihr eigenes E-Mail-Programm mit einem vorausgefüllten Text; erst wenn Sie diese E-Mail selbst absenden, erhalten wir die Angaben (siehe Kontakt).

### Downloads

Installationspakete von Sharplight Studio werden von `download.sharplight.dev` (Cloudflare, Inc., USA; Speicher Cloudflare R2) oder von GitHub (Releases) ausgeliefert. Dabei verarbeiten diese Anbieter, wie jeder Webserver, Ihre IP-Adresse und technische Daten in Logs. Wir werten davon höchstens zusammengefasste Zahlen aus (z. B. Downloads pro Plattform und Version), nicht einzelne Personen. Rechtsgrundlage: Art. 6 Abs. 1 lit. f DSGVO. Cloudflare ist nach dem EU-US Data Privacy Framework zertifiziert. Links zu GitHub, NuGet und Hugging Face führen auf deren Websites; dort gelten deren Datenschutzerklärungen.

### Sharplight Studio und die Sharplight-Bibliothek

Sharplight Studio und die Sharplight-Bibliothek verarbeiten Ihre Eingaben, Chats, Dokumente, Bilder und Aufnahmen ausschließlich auf Ihrem Gerät. Es gibt keine Telemetrie und keine Konten; wir erhalten keine Nutzungsdaten. Studio verbindet sich nur mit dem Netz, um

- nach Updates zu suchen (automatisch, in den Einstellungen abschaltbar) und Updates herunterzuladen (`download.sharplight.dev`),
- den Modellkatalog und Modelle aus dem Sharplight-Modell-Feed zu laden (`download.sharplight.dev`), und
- Modelle von Hugging Face herunterzuladen, wenn Sie das tun (es gilt die Datenschutzerklärung von Hugging Face).

Diese Anfragen enthalten wie jeder Download Ihre IP-Adresse; sie enthalten keine Inhalte Ihrer Arbeit. Für Sharplight Server ist die Organisation, die ihn betreibt, Verantwortliche; siehe [Datenschutz mit Sharplight Server]({{ '/server/gdpr/' | relative_url }}).

### Kontakt und Anfragen

Wenn Sie uns per E-Mail schreiben (auch Anfragen nach einem Angebot oder dem Early Access), verarbeiten wir Ihre Angaben (Name, E-Mail-Adresse, Unternehmen und was Sie uns mitteilen), um die Anfrage zu beantworten und gegebenenfalls ein Angebot oder einen Vertrag vorzubereiten. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO (vorvertragliche Maßnahmen) bzw. lit. f (unser berechtigtes Interesse, Anfragen zu beantworten). Wir löschen die Korrespondenz spätestens drei Jahre nach dem letzten Kontakt, wenn daraus kein Vertrag wird; für Vertragsunterlagen gelten die gesetzlichen Aufbewahrungsfristen (sieben Jahre, § 132 BAO). Wir verwenden Ihre Adresse nicht für Newsletter oder Werbung, wenn Sie dem nicht ausdrücklich zugestimmt haben, und geben Ihre Daten nicht an Dritte weiter, außer an unseren E-Mail-Dienstleister als Auftragsverarbeiter.

Wenn Sie uns auf GitHub schreiben (Issues, Pull Requests), sind Ihre Beiträge dort öffentlich; es gelten die Bedingungen von GitHub.

### Ihre Rechte

Sie haben das Recht auf Auskunft (Art. 15), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch gegen Verarbeitungen auf Grundlage berechtigter Interessen (Art. 21 DSGVO); einer Verwendung für Direktwerbung können Sie jederzeit ohne Begründung widersprechen. Eine erteilte Einwilligung können Sie jederzeit mit Wirkung für die Zukunft widerrufen. Anfragen richten Sie an [{{ site.contact_email }}](mailto:{{ site.contact_email }}); wir antworten innerhalb eines Monats. Sie können sich bei der österreichischen Datenschutzbehörde beschweren: [www.dsb.gv.at](https://www.dsb.gv.at).

Die Bereitstellung Ihrer Daten ist weder gesetzlich noch vertraglich vorgeschrieben; ohne Ihre E-Mail-Adresse können wir eine Anfrage jedoch nicht beantworten. Es findet keine automatisierte Entscheidungsfindung oder Profilbildung statt.

## Privacy policy

### Controller

Infernity Technologies GmbH, Hohe Warte 34/1/3, 1190 Vienna, Austria, [{{ site.contact_email }}](mailto:{{ site.contact_email }}) (see the [legal notice]({{ '/imprint/' | relative_url }})). Write to this address with any data protection question.

### Visiting this website

This is a static website hosted on GitHub Pages (GitHub, Inc., USA). When you visit it, GitHub processes technically necessary data, in particular your IP address, date and time, the page requested and your browser's user agent, in server logs to deliver the pages and keep the service secure. The legal basis is our legitimate interest in a secure, working website (Art. 6(1)(f) GDPR). We do not receive these logs. GitHub is certified under the EU-US Data Privacy Framework (adequacy decision, Art. 45 GDPR). Details: [GitHub's privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

{% if ga != "" -%}
### Cookies and web analytics (Google Analytics) {#analytics}

Only if you click "Accept" in the cookie notice do we use Google Analytics 4, a web analytics service of Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Ireland ("Google"). Before that, nothing is requested from Google and no cookie is set. We use it to count which pages are visited and which downloads are clicked, to improve the website and our products.

- **Data processed:** a random identifier (cookies `_ga` and `_ga_<ID>`, lifetime up to 2 years), pages visited and the referring page, date and time, browser, operating system, screen size and language, approximate location (country, region, city; derived from your IP address, which Google says it does not store for users in the EU), for downloads the file, platform and version clicked, and when you copy an install command, that command.
- **Not enabled:** Google signals, advertising features and ad personalization; we do not combine the data with other data about you.
- **Legal basis:** your consent (Art. 6(1)(a) GDPR, § 165(3) TKG 2021).
- **Recipients and third country:** Google as our processor; data may be transferred to Google LLC in the USA. Google LLC is certified under the EU-US Data Privacy Framework (adequacy decision, Art. 45 GDPR). Details: [Google's privacy policy](https://policies.google.com/privacy).
- **Retention:** event data is deleted after {{ ga_months }} months; the cookies expire after 2 years at the latest.
- **Withdrawal:** use "Cookie settings" at the bottom of every page to withdraw your consent at any time with effect for the future; no more data is sent and the analytics cookies are deleted. We store your choice only in your browser (localStorage, key `sl-consent`) and ask again after 12 months. We treat a Global Privacy Control signal from your browser as a refusal.

Apart from that we use no cookies, no advertising or tracking services, no social media plugins and no embedded third-party content (videos, maps, posts). Fonts, scripts and the documentation's search index are served from this site; no third-party CDNs or fonts are loaded.
{%- else -%}
### No cookies, no tracking

We use no cookies, no analytics, advertising or tracking services, no social media plugins and no embedded third-party content (videos, maps, posts). Fonts, scripts and the documentation's search index are served from this site; no third-party CDNs or fonts are loaded.
{%- endif %}

Your light or dark theme is stored only in your browser (localStorage, key `sl-theme`) and never transmitted. You can delete it at any time in your browser settings.

### Features that run only in your browser

- **Download page:** your operating system and processor architecture are detected in the browser to suggest the right download; nothing about them is sent{% if ga != "" %} (only with your consent to web analytics do we count which download you click){% endif %}. The version information is part of the page.
- **Search, model list:** search terms and filters are evaluated in the browser and at most written to the address bar (URL) so you can share links.
- **License sizing helper (Sharplight Server page):** the calculation runs in your browser. "Request a quote" only opens your own email program with a prefilled message; we receive the details only if you send that email yourself (see Contact).

### Downloads

Sharplight Studio installers are served from `download.sharplight.dev` (Cloudflare, Inc., USA; Cloudflare R2 storage) or from GitHub (releases). Like any web server, these providers process your IP address and technical data in logs. We use at most aggregate numbers from them (for example downloads per platform and version), never individual people. Legal basis: Art. 6(1)(f) GDPR. Cloudflare is certified under the EU-US Data Privacy Framework. Links to GitHub, NuGet and Hugging Face lead to their websites, where their privacy policies apply.

### Sharplight Studio and the Sharplight library

Sharplight Studio and the Sharplight library process your prompts, chats, documents, images and recordings only on your device. There is no telemetry and no account; we receive no usage data. Studio goes online only to

- check for updates (automatically, can be turned off in the settings) and download them (`download.sharplight.dev`),
- load the model catalog and models from the Sharplight model feed (`download.sharplight.dev`), and
- download models from Hugging Face when you do so (Hugging Face's privacy policy applies).

Like any download, these requests carry your IP address; they contain nothing of your work. For Sharplight Server, the organization that runs it is the controller; see [data protection with Sharplight Server]({{ '/server/gdpr/' | relative_url }}).

### Contact and enquiries

If you email us (including quote or early-access requests), we process your details (name, email address, company and what you tell us) to answer and, where applicable, to prepare a quote or contract. The legal basis is Art. 6(1)(b) GDPR (steps prior to a contract) or (f) (our legitimate interest in answering enquiries). We delete the correspondence at the latest three years after the last contact if no contract results; contract records are kept for the statutory period (seven years, § 132 BAO). We do not use your address for newsletters or advertising unless you have expressly agreed, and we share your details with nobody except our email provider as a processor.

If you write to us on GitHub (issues, pull requests), your contributions are public there and GitHub's terms apply.

### Your rights

You have the right of access (Art. 15), rectification (Art. 16), erasure (Art. 17), restriction of processing (Art. 18), data portability (Art. 20) and to object to processing based on legitimate interests (Art. 21 GDPR); you can object to direct marketing at any time without giving reasons. You can withdraw any consent at any time with effect for the future. Send requests to [{{ site.contact_email }}](mailto:{{ site.contact_email }}); we answer within one month. You may lodge a complaint with the Austrian data protection authority (Datenschutzbehörde): [www.dsb.gv.at](https://www.dsb.gv.at).

You are not required by law or contract to provide your data, but we cannot answer an enquiry without your email address. There is no automated decision-making or profiling.
