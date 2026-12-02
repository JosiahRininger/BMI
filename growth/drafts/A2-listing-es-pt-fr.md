# A2 draft: Spanish, Brazilian Portuguese and French listings for 2.1.2

Status: DRAFT. Nothing is entered in App Store Connect until Josiah OKs it. The steps to enter it, with the screenshots, are in `growth/drafts/A2-ship-2.1.2.md`.

Why now: version 2.1.2 (build 8) translates the whole app into Spanish (`es`), Brazilian Portuguese (`pt-BR`) and French (`fr`), but the Nov 23 baseline (A11) shows the listing in English (U.S.) only, across 175 territories. A listing in each language gives that storefront its own searchable name, subtitle and keywords, and a description people can read. BMI Calculator is most of the portfolio's downloads (numbers in the private baseline, not here: this repo is public).

App Store Connect state is unknown. `BMICalculator/LOCALIZATION.md` (Nov 23) says listings exist in 8 locales; the baseline says en-US only; no localized listing text is in the repo. Josiah confirms before anything is entered (step 1 of the ship checklist).

## Where each locale is searched

From Apple's storefront table (App Store Connect Help, "App Store localizations", read Dec 2, 2026). A storefront indexes its default localization plus the extra ones listed.

| Storefront | Default | Also indexed |
| --- | --- | --- |
| United States | English (U.S.) | Spanish (Mexico), French, Portuguese (Brazil), and others |
| Mexico, Argentina, Colombia, Chile | Spanish (Mexico) | English (U.K.) |
| Spain | Spanish (Spain) | Catalan, English (U.K.) |
| Brazil | Portuguese (Brazil) | English (U.K.) |
| France | French | English (U.K.) |
| Belgium, Switzerland | (Dutch, German) | French, English (U.K.) |
| Canada | English (Canada) | French (Canada) |
| United Kingdom | English (U.K.) | none |
| Australia | English (Australia) | English (U.K.) |

What follows from it:
- **es-MX is also searched in the US store.** Its keywords are a second keyword field for the US, so none of them repeats an English (U.S.) word. They are still Spanish, written for people in Mexico and Latin America, who are the ones reading this listing.
- **French and Portuguese (Brazil) are also listed for the US store.** Their keywords don't repeat English words either; a few repeat each other ("calcular", "ideal", "sobrepeso"), which costs a little in the US but is needed in Brazil and France.
- **en-GB is the only English in the UK** and a second English almost everywhere else, so it is a full set on its own. **en-AU shares Australia with en-GB**, so its keywords repeat nothing from en-GB. **en-CA is alone in Canada** (no en-US there), so it is a full set too.

## Rules kept

- **Health copy (CLAUDE.md):** BMI is a screening measure, not a diagnosis; WHO/CDC adult categories; adults only; a reminder to talk to a health professional; non-shaming. No diagnosis, treatment or medical-advice claims. "app Salud", "app Saúde", "app Santé", never "HealthKit".
- **The app's own words** (`Localizable.xcstrings`, 2.1.2; listed in `growth/glossary.md`): IMC, peso normal, rango / faixa / fourchette de peso normal, resumen para el médico, widget de tendencia, hoja de cálculo (CSV), herramienta de detección / ferramenta de triagem / outil de dépistage, Estándar (OMS/CDC), Asiático (puntos de acción de la OMS), compra única, sin suscripción. "BMI Calculator" and "BMI Calculator Pro" stay in English, as the app says them.
- **Only shipping features.** Every line in the descriptions is in the 2.1.2 build: metric, imperial and stone units; Standard (WHO/CDC) or Asian cutoffs; the healthy weight range for your height; history with the 7D, 30D, 90D, 1Y and All chart and the change since the first entry; the BMI widget (Home Screen and Lock Screen) and the Control Center button; Siri and Spotlight; Apple Health read and optional write; free CSV export; Pro (doctor summary PDF, 90-day trend widget, themes, no ads) and Remove Ads, both one-time.
- **Monetization (CLAUDE.md):** no price, no "sale", no countdown; free features are described as free.
- **No em or en dashes** anywhere.
- **Keywords:** at most 100 bytes in UTF-8 (an accented letter is 2), commas with no spaces, no word from that locale's name or subtitle (Apple combines the three fields), singular forms, no competitor or brand names. Accents are kept, so a keyword matches what the iOS keyboard autocorrects to; Charadinary's notes say Apple's search folds accents anyway.
- **Left out of every keyword field on purpose:** children's words (niño, criança, enfant, kid: the categories are for adults only), pregnancy (embarazo, gravidez, grossesse: BMI is flagged as inaccurate then), calories, body fat and diet (calorías, grasa, dieta, gordura, régime, calorie, fat: no such feature), "NHS" (a trademark, and it implies an endorsement), "diabetes" (a medical condition), and "app", "free" and their translations (Apple ignores them).
- **es-MX and es-ES differ where usage does:** Mexico says "estatura", "talla" (peso y talla), "bajar de peso", "gráfica" and writes 23.0; Spain says "altura", "adelgazar", "gráfico", "peso saludable", "profesional sanitario", "gratuita" and writes 23,0. The app's single Spanish file uses Spain's iOS words (such as "Ajustes", where Mexico's iOS says "Configuración"), so the es-MX copy never names a settings screen.
- **French typography** as in the app: a no-break space (U+00A0) before : ; ? and !, straight apostrophes.

`python3 -I growth/check_listing.py` checks every field below against all of this, and that `growth/drafts/A2-metadata-2.1.2.json` matches this file. After editing this file, rebuild the JSON with `python3 -I growth/check_listing.py --build`.

## Questions for Josiah

1. **What is live?** Which localizations exist in App Store Connect today, and what are the live English (U.S.) name, subtitle and keywords? The English keyword sets below assume the 2.0 text in `SUBMISSION.md` §2 (`BMI Calculator: Weight Index` / `BMI Tracker & Trend Charts`). If the live subtitle is still the 1.x `Check out your Body Mass Index`, take "body" and "mass" out of the en-GB and en-CA sets.
2. **Local names.** The four names lead with the local term (IMC, Calcul IMC) instead of "BMI Calculator", which nobody types in these languages. The app still calls itself BMI Calculator inside. OK, or keep "BMI Calculator" in front?
3. **"ideal" in keywords.** "peso ideal" and "poids idéal" are among the most common searches; the app answers them with the healthy weight range for your height. The visible copy says "peso normal", as the app does. OK to keep "ideal" as a hidden keyword?
4. **Weight-loss words in keywords** (bajar, adelgazar, perder, emagrecer, maigrir, perdre, loss, lose) mirror the "loss" already in the English (U.S.) keywords. The visible copy promises no weight loss. OK?
5. **French (Canada).** The repo's docs don't ask for fr-CA, so it isn't drafted. Without it, French speakers in Canada get the English (Canada) listing. Want one (the France text with Quebec keywords)?
6. **In-app purchase names** ("Remove Ads", "BMI Calculator Pro") are English only in App Store Connect. The app doesn't show them (it uses its own translated words), but the product page lists them. Localizing them later puts the products through review again, so this draft leaves them alone.

## Spanish (Mexico) [es-MX]

**Name:** `IMC: Índice de Masa Corporal` (28)
**Subtitle:** `Calculadora y control de peso` (29)
**Keywords:** `calcular,estatura,altura,talla,ideal,bajar,báscula,gráfica,registro,salud,obesidad,sobrepeso,kilo` (99 bytes)
**Promotional Text:** `Calcula tu IMC en segundos, mira el rango de peso normal para tu altura y sigue tu tendencia. Ahora en español. Sin cuenta: todo se queda en tu dispositivo.` (156)

The name is the exact phrase people search, with the acronym in front; the subtitle carries "calculadora" (so "calculadora imc" matches across the two fields) and "control de peso". Keywords: "calcular imc", "estatura" and "talla" (Mexico's words for height, as in "peso y talla"), "altura" (the app's word), "peso ideal", "bajar de peso", "báscula", "gráfica" and "registro de peso", and the two category names people search. No word repeats an English (U.S.) one, since this field is also searched in the US.

**What's New:**
```
BMI Calculator ahora está en español: la calculadora, el historial, los widgets y Siri. Los números se muestran con el formato de tu región. También llega en portugués de Brasil y en francés.
```

**Description:**
```
Calcula tu índice de masa corporal (IMC) en segundos y sigue cómo cambia con el tiempo. Rápida, privada y gratis.

Escribe tu peso y tu altura y obtén tu IMC al instante, con una categoría por colores y una explicación clara de lo que significa. Usa kilos y centímetros, o libras, pies y pulgadas, y elige los puntos de corte que te corresponden: Estándar (OMS/CDC) o Asiático (puntos de acción de la OMS).

LO QUE PUEDES HACER
• Calcular tu IMC en segundos, con un diseño claro y accesible
• Ver el rango de peso normal para tu altura, en tus unidades
• Guardar cada resultado en tu historial y ver tu tendencia en una gráfica de 7 días, 30 días, 90 días, un año o todo, con el cambio desde tu primer registro
• Ver tu último IMC de un vistazo con los widgets de la pantalla de inicio y de la pantalla bloqueada, y abrir la calculadora desde el centro de control
• Calcular tu IMC con Siri o desde Spotlight, sin abrir la app
• Conectar la app Salud para completar tu peso y tu altura automáticamente y, si quieres, guardar ahí tu peso y tu IMC
• Exportar tu historial como hoja de cálculo (CSV), gratis
• Usar toda la app en español, incluidos los widgets y Siri

BMI CALCULATOR PRO (OPCIONAL, COMPRA ÚNICA)
• Resumen para el médico: un PDF claro de tu historial para tu próxima cita, con las fechas que elijas
• Widget de tendencia con tu IMC de los últimos 90 días
• Temas de color para la app
• Sin anuncios
La versión gratis muestra un solo anuncio tipo banner, no personalizado. Si solo quieres quitarlo, también hay una compra única para eso. Sin suscripciones. Todo lo demás sigue siendo gratis.

TUS DATOS SE QUEDAN CONTIGO
Tus mediciones se quedan en tu dispositivo. Sin cuenta y sin registro. Tus datos de salud nunca se usan para anuncios.

SOBRE EL IMC
El IMC es una herramienta de detección y no es un diagnóstico. Las categorías son solo para adultos. No mide directamente la grasa corporal y puede ser inexacto en deportistas, personas mayores, durante el embarazo y entre distintos grupos étnicos. Esta app es solo informativa y no sustituye el consejo médico profesional. Consulta a un profesional de la salud antes de hacer cambios en tu alimentación o en tu actividad física.
```

## Spanish (Spain) [es-ES]

**Name:** `Calculadora de IMC y peso` (25)
**Subtitle:** `Tu índice de masa corporal` (26)
**Keywords:** `calcular,altura,ideal,adelgazar,perder,báscula,gráfico,evolución,saludable,obesidad,sobrepeso` (96 bytes)
**Promotional Text:** `Calcula tu IMC al momento, consulta el rango de peso normal para tu altura y sigue tu evolución. Ya en español. Sin cuenta: tus datos se quedan en tu dispositivo.` (162)

"Calculadora de IMC" is how Spain names these apps, with "peso" beside it; the subtitle is the full phrase. Keywords: "calcular imc", "altura", "peso ideal" and "peso saludable", "adelgazar" and "perder peso", "báscula", "gráfico" and "evolución" (Spain's words for the trend chart), and the category names.

**What's New:**
```
BMI Calculator ya está en español: la calculadora, el historial, los widgets y Siri. Los decimales llevan coma (22,5). También llega en portugués de Brasil y en francés.
```

**Description:**
```
Calcula tu índice de masa corporal (IMC) al momento y sigue su evolución con el tiempo. Rápida, privada y gratuita.

Introduce tu peso y tu altura y obtén tu IMC en el acto, con una categoría por colores y una explicación sencilla de lo que significa. Usa kilos y centímetros (o libras, pies y pulgadas, si lo prefieres) y elige los puntos de corte que encajan contigo: Estándar (OMS/CDC) o Asiático (puntos de acción de la OMS).

QUÉ PUEDES HACER
• Calcular tu IMC en segundos, con un diseño claro y accesible
• Consultar el rango de peso normal para tu altura, en tus unidades
• Guardar cada resultado en tu historial y seguir tu evolución en un gráfico de 7 días, 30 días, 90 días, un año o todo, con el cambio desde tu primer registro
• Echar un vistazo a tu último IMC con los widgets de la pantalla de inicio y de la pantalla bloqueada, y abrir la calculadora desde el centro de control
• Calcular tu IMC con Siri o desde Spotlight, sin abrir la app
• Conectar la app Salud para rellenar tu peso y tu altura y, si quieres, guardar allí tu peso y tu IMC
• Exportar tu historial como hoja de cálculo (CSV), gratis
• Usar toda la app en español, también los widgets y Siri

BMI CALCULATOR PRO (OPCIONAL, COMPRA ÚNICA)
• Resumen para el médico: un PDF claro de tu historial para tu próxima cita, con las fechas que elijas
• Widget de tendencia con tu IMC de los últimos 90 días
• Temas de color para la app
• Sin anuncios
La versión gratuita muestra un único banner publicitario, no personalizado. Si solo quieres quitarlo, también puedes hacerlo con una compra única. Sin suscripciones. Todo lo demás sigue siendo gratis.

PRIVACIDAD ANTE TODO
Tus mediciones se quedan en tu dispositivo. Sin cuenta y sin registro. Tus datos de salud nunca se usan para publicidad.

SOBRE EL IMC
El IMC es una herramienta de detección y no es un diagnóstico. Las categorías son solo para adultos. No mide directamente la grasa corporal y puede ser inexacto en deportistas, personas mayores, durante el embarazo y entre distintos grupos étnicos. Esta app tiene fines informativos y no sustituye el consejo médico profesional. Consulta con un profesional sanitario antes de cambiar tu alimentación o tu actividad física.
```

## Portuguese (Brazil) [pt-BR]

**Name:** `Calculadora IMC: Peso e Altura` (30)
**Subtitle:** `Seu índice de massa corporal` (28)
**Keywords:** `calcular,ideal,emagrecer,balança,controle,evolução,gráfico,saúde,obesidade,sobrepeso,saudável` (99 bytes)
**Promotional Text:** `Calcule seu IMC em segundos, veja a faixa de peso normal para sua altura e acompanhe sua evolução no gráfico. Agora em português. Sem conta: tudo fica no seu aparelho.` (167)

"Calculadora IMC" and "peso e altura" are how Brazilian listings and searches put it; the subtitle is the full phrase. Keywords: "calcular imc", "peso ideal" and "peso saudável", "emagrecer", "balança", "controle de peso", "evolução" and "gráfico", "saúde", and the category names (PAHO and Ministério da Saúde terms, as in the app).

**What's New:**
```
O BMI Calculator agora está em português: calculadora, histórico, widgets e Siri. Os números usam vírgula decimal (22,5). O app também chega em espanhol e em francês.
```

**Description:**
```
Calcule seu Índice de Massa Corporal (IMC) em segundos e acompanhe a evolução ao longo do tempo. Rápido, privado e grátis.

Informe seu peso e sua altura e veja seu IMC na hora, com a categoria em cores e uma explicação simples do que o número significa. Use quilos e centímetros, ou libras, pés e polegadas, e escolha os pontos de corte: Padrão (OMS/CDC) ou Asiático (pontos de ação da OMS).

O QUE VOCÊ PODE FAZER
• Calcular seu IMC em segundos, com um visual claro e acessível
• Ver a faixa de peso normal para a sua altura, nas suas unidades
• Salvar cada resultado no histórico e acompanhar sua evolução no gráfico de 7 dias, 30 dias, 90 dias, 1 ano ou tudo, com a variação desde o primeiro registro
• Ver seu IMC mais recente num relance com os widgets da Tela de Início e da Tela Bloqueada, e abrir a calculadora pela Central de Controle
• Calcular o IMC com a Siri ou pelo Spotlight, sem abrir o app
• Conectar o app Saúde para preencher seu peso e sua altura e, se quiser, salvar lá seu peso e seu IMC
• Exportar seu histórico como planilha (CSV), de graça
• Usar o app inteiro em português, inclusive os widgets e a Siri

BMI CALCULATOR PRO (OPCIONAL, COMPRA ÚNICA)
• Resumo para o médico: um PDF organizado do seu histórico para a sua próxima consulta, com as datas que você escolher
• Widget de tendência com seu IMC dos últimos 90 dias
• Temas de cores para o app
• Sem anúncios
A versão grátis mostra um único banner de anúncio, não personalizado. Se você só quer tirar o anúncio, também existe uma compra única só para isso. Sem assinatura. Todo o resto continua grátis.

SEUS DADOS FICAM COM VOCÊ
Suas medições ficam no seu aparelho. Sem conta e sem cadastro. Seus dados de saúde nunca são usados para anúncios.

SOBRE O IMC
O IMC é uma ferramenta de triagem e não é um diagnóstico. As categorias valem apenas para adultos. Ele não mede diretamente a gordura corporal e pode ser impreciso para atletas, pessoas idosas, durante a gravidez e entre diferentes grupos étnicos. Este app é apenas informativo e não substitui a orientação médica profissional. Consulte um profissional de saúde antes de mudar sua alimentação ou sua atividade física.
```

## French (France) [fr-FR]

**Name:** `Calcul IMC : poids et taille` (28)
**Subtitle:** `Indice de masse corporelle` (26)
**Keywords:** `calculer,calculatrice,idéal,suivi,courbe,maigrir,perdre,balance,santé,obésité,surpoids,kilo` (95 bytes)
**Promotional Text:** `Calculez votre IMC, voyez la fourchette de poids normal pour votre taille et suivez votre courbe. Désormais en français. Sans compte : tout reste sur votre appareil.` (165)

"Calcul IMC" is the phrase French searches and listings use, and "poids et taille" says what you enter (the app's "taille" for height); the subtitle is the full phrase. Keywords: "calculer" and "calculatrice" (imc), "poids idéal", "suivi du poids", "courbe de poids" (France's word for the trend chart), "maigrir" and "perdre du poids", "balance", "santé", and the category names. French (France) is also the French listing for Belgium and Switzerland.

**What's New:**
```
BMI Calculator parle désormais français : calcul, historique, widgets et Siri. Les nombres s'affichent avec une virgule décimale (22,5). L'app arrive aussi en espagnol et en portugais du Brésil.
```

**Description:**
```
Calculez votre indice de masse corporelle (IMC) en quelques secondes et suivez son évolution dans le temps. Rapide, privée et gratuite.

Saisissez votre poids et votre taille : votre IMC s'affiche aussitôt, avec une catégorie en couleur et une explication claire de ce que le chiffre signifie. Utilisez les kilos et les centimètres, ou les livres, pieds et pouces, et choisissez vos seuils : Standard (OMS/CDC) ou Asiatique (seuils d'action de l'OMS).

CE QUE VOUS POUVEZ FAIRE
• Calculer votre IMC en quelques secondes, avec une interface claire et accessible
• Voir la fourchette de poids normal pour votre taille, dans vos unités
• Enregistrer chaque résultat dans votre historique et suivre votre courbe sur 7 jours, 30 jours, 90 jours, 1 an ou tout l'historique, avec la variation depuis votre premier relevé
• Voir votre dernier IMC d'un coup d'œil grâce aux widgets de l'écran d'accueil et de l'écran verrouillé, et ouvrir le calcul depuis le centre de contrôle
• Calculer votre IMC avec Siri ou depuis Spotlight, sans ouvrir l'app
• Connecter l'app Santé pour préremplir votre poids et votre taille et, si vous le souhaitez, y enregistrer votre poids et votre IMC
• Exporter votre historique sous forme de tableur (CSV), gratuitement
• Utiliser toute l'app en français, widgets et Siri compris

BMI CALCULATOR PRO (FACULTATIF, ACHAT UNIQUE)
• Résumé pour votre médecin : un PDF clair de votre historique pour votre prochain rendez-vous, sur les dates de votre choix
• Widget de tendance avec votre IMC des 90 derniers jours
• Thèmes de couleur pour l'app
• Aucune publicité
La version gratuite affiche une seule bannière publicitaire, non personnalisée. Si vous voulez seulement la retirer, un achat unique existe aussi. Sans abonnement. Tout le reste est gratuit.

VOS DONNÉES RESTENT CHEZ VOUS
Vos mesures restent sur votre appareil. Pas de compte, pas d'inscription. Vos données de santé ne servent jamais à la publicité.

À PROPOS DE L'IMC
L'IMC est un outil de dépistage : ce n'est pas un diagnostic. Les catégories s'appliquent uniquement aux adultes. L'IMC ne mesure pas directement la masse grasse et peut être imprécis chez les sportifs, les personnes âgées, pendant la grossesse et selon les origines ethniques. Cette app est fournie à titre informatif et ne remplace pas un avis médical professionnel. Consultez un professionnel de santé avant de modifier votre alimentation ou votre activité physique.
```

## English keyword fields

Only the keyword field changes in these three. Name, subtitle, description and promotional text stay the English (U.S.) ones; if a localization doesn't exist yet, create it with the English (U.S.) text and these keywords. Every set avoids the words of both documented English (U.S.) names and subtitles (bmi, calculator, weight, index, tracker, trend, charts, healthy, range).

These replace the older sets in `ASO.md` §6 and `LOCALIZATION.md`, which repeated the name ("bmi", "weight") and used words this app can't stand behind: "nhs" (a trademark), "kid" (adults only), "pregnancy", "diabetes", "calorie" and "fat".

## English (U.K.) [en-GB]

**Keywords:** `stone,pound,body,mass,loss,height,ideal,obesity,overweight,scale,diary,centimetre,widget,asian` (94 bytes)

A full set: it is the only English listing in the UK and the second one in most other stores. "stone" and "pound" (stones and pounds, a shipping unit), "body" and "mass" (body mass index with the name's "index"), "diary" and "centimetre" (UK words), "asian" (the WHO Asian cutoffs, which UK guidance also uses).

**What's New:** the English text under English (U.S.) below, if this localization exists.

## English (Australia) [en-AU]

**Keywords:** `kilo,kg,metric,fitness,graph,history,progress,monitor,lose,adult,wellbeing,log,record,measure,health` (100 bytes)

Australia also searches the U.K. keywords, so nothing here repeats them. "kilo" and "kg" (how Australians weigh), "adult" (the categories are for adults), "wellbeing", and the history and progress words.

**What's New:** the English text under English (U.S.) below, if this localization exists.

## English (Canada) [en-CA]

**Keywords:** `body,mass,loss,height,ideal,pound,kg,feet,obesity,overweight,metric,imperial,scale,health,widget` (96 bytes)

A full set: English (U.S.) isn't searched in Canada once English (Canada) exists. Canadians give body weight in pounds and height in feet and inches, with metric alongside, so both systems are here.

**What's New:** the English text under English (U.S.) below, if this localization exists.

## English (U.S.) [en-US]

Nothing else changes in the U.S. listing. It needs What's New for 2.1.2, which the other English localizations take as well:

**What's New:**
```
BMI Calculator now speaks Spanish, Brazilian Portuguese and French, including the widgets and Siri. Numbers follow your region's format, and a few English labels read better (no more "1 entries").
```
