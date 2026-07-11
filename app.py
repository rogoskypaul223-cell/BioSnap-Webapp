import streamlit as st
import datetime
import random
import streamlit.components.v1 as components
# Import des QR-Code Scanners für Streamlit
try:
    from streamlit_qrcode_scanner import st_qrcode_scanner
except ImportError:
    # Fallback-Hinweis, falls das Paket in der Umgebung noch fehlt
    pass

# --- 1. INITIALISIERUNG ---
if 'cloud_klassen' not in st.session_state:
    st.session_state.cloud_klassen = {}
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'role' not in st.session_state:
    st.session_state.role = "Schüler"
if 'user_name' not in st.session_state:
    st.session_state.user_name = ""
if 'active_view' not in st.session_state:
    st.session_state.active_view = "Ankündigungen"
if 'archiv' not in st.session_state:
    st.session_state.archiv = []
if 'announcements' not in st.session_state:
    st.session_state.announcements = []
if 'selected_class' not in st.session_state:
    st.session_state.selected_class = None
if 'edit_index' not in st.session_state:
    st.session_state.edit_index = None
if 'expanded_folders' not in st.session_state:
    st.session_state.expanded_folders = set()
if 'temp_image' not in st.session_state:
    st.session_state.temp_image = None

# Speicher für zeitgesteuerte Pop-up Nachrichten beim Verschieben
if 'move_success_msg' not in st.session_state:
    st.session_state.move_success_msg = None

# Steuerung für das Anzeigen des "Formulars" im Experimente-Pool
if 'show_add_form' not in st.session_state:
    st.session_state.show_add_form = {}

# Steuerung für das Ausklappen der Details einzelner Experimente
if 'expanded_experiments' not in st.session_state:
    st.session_state.expanded_experiments = set()

# Steuerung für das Ausklappen der exakten Labor-Angaben im Inspirationsbereich
if 'expanded_labor_details' not in st.session_state:
    st.session_state.expanded_labor_details = set()

# Speicher für den fächerübergreifenden Experimente-Pool (Klassen 7-13)
if 'experimente_pool' not in st.session_state:
    st.session_state.experimente_pool = {f"Klasse {i}": [] for i in range(7, 14)}

# --- GROSSE INSPIRATIONS-DATENBANK ---
URSPRUENGLICHE_INSPIRATIONEN = [
    {
        "id": "insp_01", 
        "stufe": "Klasse 7", 
        "titel": "Der klassische Stärkenachweis mit Iod", 
        "material": "Kartoffelscheibe, Brot, Banane, Lugolsche Lösung, Pipette, Uhrgläser.", 
        "durchfuehrung": "Die verschiedenen Lebensmittelproben auf je ein Uhrglas legen. Mit der Pipette 1-2 Tropfen der Lugolschen Lösung direkt auf die Proben geben. Die Farbveränderung beobachten.", 
        "hinweise": "Blaufärbung shows Stärke an. Iod-Lösung fleckt stark auf Kleidung und Haut!\n\n📋 **Analoge Box – Gefahrstoffe & Entsorgung:**\n⚠️ Lugolsche Lösung / Iod-Kaliumiodid-Lösung\n🗑️ **Entsorgung:** Mit viel Wasser verdünnt über den Abfluss entsorgen oder im Behälter für *halogenhaltige organische Lösemittel* sammeln.",
        "labor_details": "- Proben: Jeweils ca. $5\\text{ g}$ frische Substanz.\n- Reagenz: $2\\text{ ml}$ Lugolsche Lösung ($c = 0{,}05\\text{ mol/l}$).\n- Dosierung: Genau $2\\text{ Tropfen}$ ($\\approx 0{,}1\\text{ ml}$) pro Probe."
    },
    {
        "id": "insp_02", 
        "stufe": "Klasse 8", 
        "titel": "Nachweis von Sauerstoff bei der Photosynthese", 
        "material": "Wasserpest (Elodea), großes Becherglas, Glastrichter, Reagenzglas, Wasser, Lichtquelle (Lampe), Holzspan.", 
        "durchfuehrung": "Wasserpest unter einem umgedrehten Glastrichter in das Becherglas legen. Ein mit Wasser gefülltes Reagenzglas über den Trichterhals stülpen. Stark beleuchten. Nach Gasentwicklung die Glimmspanprobe durchführen.", 
        "hinweise": "Glimmspan leuchtet hell auf (Sauerstoffnachweis).",
        "labor_details": "- Biomasse: $10\\text{ g}$ frische Elodea-Sprosse.\n- Flüssigkeit: $600\\text{ ml}$ Leitungswasser (zur CO2-Anreicherung vorher mit $1\\text{ g}$ Natriumhydrogencarbonat versetzt).\n- Gefäßvolumen: $18\\text{ ml}$ Standard-Reagenzglas."
    },
    {
        "id": "insp_03", 
        "stufe": "Klasse 9", 
        "titel": "Enzymatische Spaltung von Stärke durch Amylase", 
        "material": "Stärkelösung (1%), Speichel oder gekaufte Amylase, 2 Reagenzgläser, Wasserbad (37°C), Lugolsche Lösung.", 
        "durchfuehrung": "In beide Reagenzgläser Stärkelösung füllen. In Glas A Amylase geben, in Glas B nur Wasser. Beide Gläser 10 Min. im Wasserbad temperieren. Anschließend mit Lugolscher Lösung testen.", 
        "hinweise": "In Glas A verschwindet die Blaufärbung mit der Zeit, da die Amylase die Stärke in Zucker spaltet.",
        "labor_details": "- Substrat: $5\\text{ ml}$ lösliche Stärkelösung ($w = 1\\%$, d.h. $10\\text{ g/l}$).\n- Enzym: $1\\text{ ml}$ Amylase-Lösung ($0{,}5\\%$ig) oder $1\\text{ ml}$ verdünnter Speichel (1:1 mit dest. Wasser).\n- Wasserbad-Temperatur: Exakt $37^\\circ\\text{C}$ ($\\pm 1^\\circ\\text{C}$)."
    },
    {
        "id": "insp_10", 
        "stufe": "Klasse 10", 
        "titel": "Die Biuret-Reaktion (Proteinnachweis)", 
        "material": "Eiklar-Lösung oder Milch, verdünnte Natronlauge (NaOH), verdünnte Kupfersulfatlösung (CuSO4), Reagenzgläser, Pipetten.", 
        "durchfuehrung": "Die Proteinlösung in ein Reagenzglas geben und mit etwa dem gleichen Volumen Natronlauge versetzen. Anschließend wenige Tropfen Kupfersulfatlösung hinzugeben und leicht schütteln.", 
        "hinweise": "Ein violetter Farbumschlag zeigt Peptidbindungen an. Vorsicht beim Umgang mit Natronlauge (ätzend)!\n\n📋 **Analoge Box – Gefahrstoffe & Entsorgung:**\n⚠️ Kupfersulfatlösung (Xn, N), Natronlauge (C)\n🗑️ **Entsorgung:** Die Reste dürfen nicht im Abfluss landen. Bitte im Behälter für *schwermetallhaltige Abfälle und Salzlösungen* sammeln.",
        "labor_details": "- Probe: $3\\text{ ml}$ Albuminstrahl (Eiklar 1:5 verdünnt) oder frische Kuhmilch.\n- Lauge: $3\\text{ ml}$ Natronlauge ($c = 2\\text{ mol/l}$ bzw. $w \\approx 8\\%$).\n- Indikator: $3\\text{ bis } 5\\text{ Tropfen}$ Kupfersulfat-Lösung ($w = 1\\%$, d.h. $10\\text{ g}$ $\\text{CuSO}_4 \\cdot 5\\text{H}_2\\text{O}$ pro Liter)."
    },
    {
        "id": "insp_11", 
        "stufe": "Klasse 11", 
        "titel": "Isolierung von DNA aus Zwiebeln oder Tomaten", 
        "material": "Zwiebel oder Tomate, Messer, Mörser/Pistill, Kochsalz, Spülmittel, destilliertes Wasser, feines Sieb/Kaffeefilter, eiskalter Spiritus (Ethanol 96%), Reagenzglas.", 
        "durchfuehrung": "Gewebe zerkleidern und mit einer Mischung aus Wasser, Spülmittel und Salz zerreiben. Durch ein Sieb filtrieren. Das Filtrat in ein Reagenzglas füllen und vorsichtig mit eiskaltem Ethanol überschichten.", 
        "hinweise": "An der Grenzphase fallen weiße, fädige DNA-Schlieren aus. Der Spiritus muss zwingend eiskalt sein.\n\n📋 **Analoge Box – Gefahrstoffe & Entsorgung:**\n🔥 Ethanol / Brennspiritus (F)\n🗑️ **Entsorgung:** Reste im Sammelbehälter für *organische Lösemittel (halogenfrei)* sammeln.",
        "labor_details": "- Ausgangsmaterial: $20\\text{ g}$ gewürfelte Zwiebel.\n- Lyse-Puffer: $30\\text{ ml}$ dest. Wasser gemischt mit $5\\text{ g}$ Kochsalz ($\\text{NaCl}$) und $5\\text{ ml}$ klassischem Spülmittel (konzentriert).\n- Fällung: Genau $15\\text{ ml}$ eiskaltes Ethanol ($w = 96\\%$, gelagert bei $-18^\\circ\\text{C}$)."
    },
    {
        "id": "insp_06", 
        "stufe": "Klasse 7", 
        "titel": "Trennverfahren: Chromatographie von Filzstiftfarben", 
        "material": "Rundfilterpapier, Filzstifte (wasserlöslich), Kapillarröhrchen/Pipette, Becherglas, Wasser.", 
        "durchfuehrung": "Einen schwarzen oder braunen Punkt auf die Mitte des Filterpapiers malen. Ein Loch in die Mitte stechen, einen kleinen Papierwickel als Docht hineinstecken und diesen in ein wassergefülltes Becherglas hängen.", 
        "hinweise": "Zeigt eindrucksvoll, dass Farben Mischungen aus verschiedenen Grundfarbtönen sind.",
        "labor_details": "- Fließmittel: Genau $20\\text{ ml}$ destilliertes Wasser (oder optional ein Gemisch aus $15\\text{ ml}$ Ethanol und $5\\text{ ml}$ Wasser für permanente Stifte).\n- Papier: Rundfilter mit Durchmesser $d = 110\\text{ mm}$."
    },
    {
        "id": "insp_07", 
        "stufe": "Klasse 8", 
        "titel": "Brennende Kerze unter dem Glas", 
        "material": "Teelicht, verschieden große Einmachgläser, Stoppuhr, flacher Teller mit etwas Wasser.", 
        "durchfuehrung": "Das Teelicht anzünden, auf den Teller stellen und das Glas darüberstülpen. Die Zeit messen, bis die Kerze erlischt. Mit unterschiedlichen Glasgrößen wiederholen.", 
        "hinweise": "Dient zur Erarbeitung der Zusammensetzung der Luft (Sauerstoffverbrauch).",
        "labor_details": "- Sperrflüssigkeit: $50\\text{ ml}$ gefärbtes Wasser auf dem Teller.\n- Rezipienten: Drei Gläser mit exakt definierten Volumina von $250\\text{ ml}$, $500\\text{ ml}$ und $1000\\text{ ml}$ zur mathematischen Verhältnisrechnung."
    },
    {
        "id": "insp_08", 
        "stufe": "Klasse 9", 
        "titel": "Nachweis von Kohlenstoffdioxid mit Kalkwasser", 
        "material": "Kalkwasser (Calciumhydroxid-Lösung), Reagenzglas, Strohhalm, Brausetablette, Wasser.", 
        "durchfuehrung": "Kalkwasser in ein Reagenzglas füllen. Mit dem Strohhalm vorsichtig die eigene Atemluft hineinpusten. Alternativ das Gas einer Brausetablette hineinleiten. Die Trübung beobachten.", 
        "hinweise": "Die milchige Trübung durch Calciumcarbonat-Ausfällung ist der spezifische Nachweis für CO2.",
        "labor_details": "- Nachweisreagenz: $8\\text{ ml}$ frisch filtrierte, gesättigte Calciumhydroxid-Lösung ($\\text{Ca(OH)}_2$, ca. $1{,}7\\text{ g/l}$).\n- Gasquelle: $1/2$ Brausetablette ($\\approx 2\\text{ g}$) in $10\\text{ ml}$ Reaktionswasser."
    }
]

# Initialisierung des aktiven Inspirations-Pools
if 'verfuegbare_inspirationen' not in st.session_state:
    st.session_state.verfuegbare_inspirationen = list(URSPRUENGLICHE_INSPIRATIONEN)
if 'aktuelle_auswahl' not in st.session_state:
    random.shuffle(st.session_state.verfuegbare_inspirationen)
    st.session_state.aktuelle_auswahl = st.session_state.verfuegbare_inspirationen[:3]

# --- HELFERFUNKTION FÜR BILD-ERKENNUNG ---
def ist_bild_datei(dateiname):
    name_lower = dateiname.lower()
    return name_lower.endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif'))

# --- 2. LOGIN MODUL ---
def login_module():
    st.markdown("<h1 style='text-align: center; color: #4caf50;'>🧬 BioSnap Login</h1>", unsafe_allow_html=True)
    with st.container(border=True):
        username = st.text_input("Forschername / Kürzel:")
        password = st.text_input("Passwort:", type="password")
        
        st.write("Wähle deine Rolle für die Anmeldung:")
        c1, c2 = st.columns(2)
        
        if c1.button("👨‍🎓 Als Schüler anmelden", use_container_width=True):
            if username and password == "1":
                st.session_state.logged_in = True
                st.session_state.role = "Schüler"
                st.session_state.user_name = username
                st.session_state.admin_rights = True 
                st.rerun()
            elif not username:
                st.error("Bitte gib einen Forschernamen ein.")
            else:
                st.error("Schüler-Passwort falsch.")
                
        if c2.button("👨‍🏫 Als Lehrkraft anmelden", use_container_width=True):
            if username and password == "2":
                st.session_state.logged_in = True
                st.session_state.role = "Admin"
                st.session_state.user_name = username
                st.session_state.admin_rights = True
                st.rerun()
            elif not username:
                st.error("Bitte gib ein Kürzel ein.")
            else:
                st.error("Lehrer-Passwort falsch.")

# --- 3. ANKÜNDIGUNGEN ---
def announcements_page():
    st.subheader("📢 Ankündigungen & News")
    if st.session_state.role == "Admin":
        with st.expander("📝 Nachricht verfassen"):
            klassen_liste = ["Alle (Allgemein)"] + list(st.session_state.cloud_klassen.keys())
            target_selection = st.selectbox("Senden an:", klassen_liste)
            msg = st.text_area("Inhalt:")
            if st.button("Senden"):
                if msg:
                    entry = {
                        "type": "manual", 
                        "user": st.session_state.user_name, 
                        "target": target_selection, 
                        "text": msg, 
                        "time": datetime.datetime.now().strftime("%d.%m. - %H:%M")
                    }
                    st.session_state.announcements.insert(0, entry)
                    st.rerun()
                    
    st.divider()
    user_class = st.session_state.get("selected_class", "Alle (Allgemein)")
    display_feed = st.session_state.announcements if st.session_state.role == "Admin" else [a for a in st.session_state.announcements if a["target"] == "Alle (Allgemein)" or a["target"] == user_class]
    
    for a in display_feed:
        with st.container(border=True):
            st.markdown(f"**👨‍🏫 {a['user']}** an *{a['target']}* | <small>{a['time']}</small>", unsafe_allow_html=True)
            st.write(a["text"])

# --- HELFERFUNKTION ZUR PROTOKOLLANZEIGE ---
def zeige_protokoll_details(p):
    st.write(f"**Beteiligte Schüler:** {p.get('schueler_namen', 'Nicht angegeben')}")
    st.write(f"**Datum des Experiments:** {p.get('exp_datum', 'Nicht angegeben')}")
    st.write(f"**Gruppe:** {p['gruppe']}")
    st.write(f"**Hypothese:** {p['hypothese']}")
    st.write(f"**Stoffinfo:** {p.get('stoff_info', 'Keine')} ({', '.join(p.get('sub_info', []))})")
    st.write(f"**Materialien/Geräte:** {p.get('materialien', 'Keine')}")
    st.write(f"**Chemikalien/Proben:** {p.get('chemikalien', 'Keine')}")
    st.write(f"**Durchführung:** {p.get('durchfuehrung', 'Keine')}")
    
    st.markdown("**Beobachtungen:**")
    st.write(f"- *Optik:* {p.get('obs_optik', 'Keine')}")
    st.write(f"- *Geruch:* {p.get('obs_geruch', 'Keine')}")
    st.write(f"- *Verhalten:* {p.get('obs_verhalten', 'Keine')}")
    
    st.markdown("**Messergebnisse:**")
    st.write(f"- *Temperatur:* {p.get('mess_temp', 'Nicht gemessen')}")
    st.write(f"- *pH-Wert:* {p.get('mess_ph', 'Nicht gemessen')}")
    st.write(f"- *Masse:* {p.get('mess_masse', 'Nicht gemessen')}")
    st.write(f"- *Volumen:* {p.get('mess_volumen', 'Nicht gemessen')}")
    
    st.write(f"**Auswertung:** {p['ausw']}")
    if p.get('image'):
        st.image(p['image'], width=200, caption="Schüler-Foto")

# --- 4. KLASSEN MANAGEMENT ---
def cloud_management():
    if st.session_state.role == "Admin":
        st.subheader("👨‍🏫 Lehrer-Zentrale (Klassenverwaltung)")
        
        with st.expander("➕ Neue Klasse erstellen"):
            c1, c2 = st.columns(2)
            neue_klasse = c1.text_input("Klassenname:")
            klassen_pw = c2.text_input("Passwort:", type="password")
            if st.button("Klasse anlegen"):
                if neue_klasse and klassen_pw:
                    if neue_klasse not in st.session_state.cloud_klassen:
                        st.session_state.cloud_klassen[neue_klasse] = {
                            "pw": klassen_pw, "proben": [], "folders": {}, "material": "", "vorschriften": []
                        }
                        st.rerun()

        st.divider()
        
        for k_name, k_data in st.session_state.cloud_klassen.items():
            if "vorschriften" not in k_data:
                k_data["vorschriften"] = []
                
            with st.expander(f"💎 Klasse: {k_name}"):
                tab_files, tab_uploads = st.tabs(["📂 Ordner-Verwaltung", "📥 Schüler-Protokolle & Bewertung"])
                
                with tab_files:
                    c_ord1, c_ord2 = st.columns([3, 1])
                    new_folder = c_ord1.text_input("Neuer Ordnername:", key=f"f_{k_name}")
                    if c_ord2.button("Anlegen", key=f"btn_f_{k_name}"):
                        if new_folder: k_data["folders"][new_folder] = []; st.rerun()
                    
                    for folder, files in k_data["folders"].items():
                        f_id = f"{k_name}_{folder}"
                        with st.container(border=True):
                            c1, c2 = st.columns([0.9, 0.1])
                            c1.write(f"**📁 {folder}**")
                            if c2.button("🗑️", key=f"del_{f_id}"):
                                del k_data["folders"][folder]; st.rerun()
                            
                            for f in files:
                                st.write(f"📄 {f['filename']}")
                                if f.get('image_data'):
                                    st.image(f['image_data'], width=200)
                                elif ist_bild_datei(f['filename']) and isinstance(f['content'], bytes):
                                    st.image(f['content'], width=200)
                                    
                with tab_uploads:
                    st.markdown("### Eingegangene Protokolle")
                    klasse_protokolle = [p for p in st.session_state.archiv if p.get("klasse") == k_name]
                    
                    if not klasse_protokolle:
                        st.info("Noch keine Protokolle von Schülern für diese Klasse hochgeladen.")
                    else:
                        for idx, p in enumerate(klasse_protokolle):
                            with st.container(border=True):
                                st.markdown(f"#### 📄 {p['exp']} (ID: {p['id']})")
                                st.caption(f"Eingereicht von: **{p['user']}** am {p['date']}")
                                
                                with st.columns(1)[0]:
                                    zeige_protokoll_details(p)
                                
                                st.markdown("---")
                                st.markdown("**📝 Bewertung & Feedback**")
                                note = st.selectbox(f"Note/Punkte für {p['user']}:", ["Keine", "Sehr gut (1)", "Gut (2)", "Befriedigend (3)", "Ausreichend (4)", "Mangelhaft (5)", "Ungenügend (6)"], key=f"note_{k_name}_{idx}")
                                feedback = st.text_area(f"Rückmeldung an {p['user']}:", value=p.get("lehrer_feedback", ""), key=f"feed_{k_name}_{idx}")
                                
                                if st.button(f"Bewertung für {p['user']}", key=f"save_feed_{k_name}_{idx}"):
                                    p["lehrer_note"] = note
                                    p["lehrer_feedback"] = feedback
                                    st.success("Bewertung erfolgreich gespeichert!")
                                    st.rerun()
    else:
        st.subheader("🏫 Schüler-Klassenbereich")
        if not st.session_state.selected_class:
            pw = st.text_input("Klassen-Passwort:", type="password")
            if st.button("Verbinden"):
                for k, v in st.session_state.cloud_klassen.items():
                    if v['pw'] == pw: 
                        st.session_state.selected_class = k
                        st.rerun()
        else:
            aktuelle_klasse = st.session_state.cloud_klassen.get(st.session_state.selected_class, {})
            st.success(f"Verbunden mit Klasse: {st.session_state.selected_class}")
            
            # --- 📁 UNTERRICHTSMATERIALIEN ---
            st.markdown("### 📁 Unterrichtsmaterialien")
            for folder_name, files in aktuelle_klasse.get("folders", {}).items():
                with st.expander(f"📁 {folder_name}"):
                    for f in files:
                        if isinstance(f["content"], bytes):
                            if ist_bild_datei(f['filename']):
                                st.image(f['content'], caption=f['filename'], width=300)
                            else:
                                st.download_button(f"📄 {f['filename']} laden", data=f["content"], file_name=f["filename"])
                        else:
                            st.markdown(f["content"])
                            if f.get('image_data'):
                                mazing_img = f.get('image_data')
                                st.image(mazing_img, caption="Zugehörige Abbildung / Skizze", width=300)

            st.markdown("### 📤 Meine hochgeladenen Protokolle")
            meine_uploads = [p for p in st.session_state.archiv if p['user'] == st.session_state.user_name and p.get("klasse") == st.session_state.selected_class]
            if not meine_uploads:
                st.info("Du hast noch kein Protokoll in diese Klasse hochgeladen.")
            else:
                for p in meine_uploads:
                    with st.container(border=True):
                        st.markdown(f"**📄 {p['exp']}** (ID: {p['id']})")
                        st.caption(f"Status: In der Klasse freigegeben | Datum: {p['date']}")
            
            st.markdown("### 📝 Meine Bewertungen & Feedback vom Lehrer")
            meine_bewerteten = [p for p in st.session_state.archiv if p['user'] == st.session_state.user_name and p.get("klasse") == st.session_state.selected_class]
            for p in meine_bewerteten:
                if p.get("lehrer_note") or p.get("lehrer_feedback"):
                    with st.container(border=True):
                        st.write(f"**Versuch:** {p['exp']}")
                        st.write(f"🏅 **Note:** {p.get('lehrer_note', 'Noch nicht benotet')}")
                        st.write(f"💬 **Feedback:** {p.get('lehrer_feedback', 'Kein Feedback hinterlassen')}")

            if st.button("Klasse verlassen"): 
                st.session_state.selected_class = None
                st.rerun()

# --- DYNAMISCHES INSPIRATIONS-FORUM (KI-STREAMS) ---
def inspirations_forum_page():
    st.subheader("💡 KI-Inspirations-Stream für Experimente")
    st.write("Lasse dich von ständig neuen Experimenten inspirieren. Kopierte Versuche wandern in deinen Pool und machen sofort Platz für frische Vorschläge!")
    
    # --- AUTOMATISCHES 8-SEKUNDEN POP-UP BANNER ---
    if st.session_state.move_success_msg:
        st.success(st.session_state.move_success_msg, icon="📥")
        
        # Ein unsichtbares HTML-Element mit JS, das nach genau 8 Sekunden den State im Hintergrund neutral leert
        components.html(
            """
            <script>
                setTimeout(function() {
                    window.parent.postMessage({type: 'streamlit:set_item', value: 'clear_msg'}, '*');
                }, 8000);
            </script>
            """,
            height=0,
            width=0
        )
        
        # Ein sicherer, unsichtbarer Timeout-Trigger ohne fehlerhafte Klicks
        if 'last_msg_time' not in st.session_state:
            st.session_state.last_msg_time = datetime.datetime.now()
        
        if (datetime.datetime.now() - st.session_state.last_msg_time).total_seconds() >= 8:
            st.session_state.move_success_msg = None
            del st.session_state.last_msg_time
            st.rerun()

    if st.button("🔄 Andere Experimente vorschlagen (Neu mischen)"):
        uebrige = [x for x in st.session_state.verfuegbare_inspirationen if x not in st.session_state.aktuelle_auswahl]
        if len(uebrige) < 3:
            st.session_state.verfuegbare_inspirationen = list(URSPRUENGLICHE_INSPIRATIONEN)
            uebrige = list(URSPRUENGLICHE_INSPIRATIONEN)
        random.shuffle(uebrige)
        st.session_state.aktuelle_auswahl = uebrige[:3]
        st.rerun()

    st.divider()

    if not st.session_state.aktuelle_auswahl:
        st.info("Alle Experimente aus der Datenbank befinden sich bereits in deinem Pool! Klicke oben auf Aktualisieren, um die Liste zurückzusetzen.")
    else:
        for idx, item in enumerate(list(st.session_state.aktuelle_auswahl)):
            item_id = item['id']
            with st.container(border=True):
                # Grobe Übersicht
                st.markdown(f"### 🔬 {item['titel']}")
                st.caption(f"🎯 **Empfohlene Stufe:** {item['stufe']}")
                
                # Klick-Bereich für tiefe Labor-Details
                labor_is_expanded = item_id in st.session_state.expanded_labor_details
                labor_btn_label = "🔼 Experiment-Details ausblenden" if labor_is_expanded else "👁️ Alle Details & Labor-Angaben anzeigen"
                
                if st.button(labor_btn_label, key=f"toggle_labor_{item_id}"):
                    if labor_is_expanded:
                        st.session_state.expanded_labor_details.remove(item_id)
                    else:
                        st.session_state.expanded_labor_details.add(item_id)
                    st.rerun()
                
                if labor_is_expanded:
                    st.markdown("---")
                    st.markdown(f"**🛠️ Benötigte Materialien & Geräte:**\n{item.get('material', 'Keine Angaben')}")
                    st.markdown(f"**🔬 Durchführung & Ablauf:**\n{item.get('durchfuehrung', 'Keine Angaben')}")
                    st.markdown(f"**⚠️ Wichtige Zusatzinformationen & Sicherheit:**\n{item.get('hinweise', 'Keine Angaben')}")
                    
                    # Sicheres Laden der reinen Werte & Einheiten
                    labor_text = item.get('labor_details', 'Keine präzisen Einwaagen hinterlegt.')
                    st.info(labor_text)
                
                st.write("")
                
                # Button zum automatischen Kopieren in den Experimente-Pool
                if st.button(f"📥 In Experimente-Pool kopieren", key=f"copy_to_pool_{item_id}"):
                    ziel_stufe = item['stufe']
                    if ziel_stufe in st.session_state.experimente_pool:
                        
                        # Laborangaben ohne Präfixe direkt anhängen
                        labor_text = item.get('labor_details', '')
                        kopiertes_material = item.get('material', '') + "\n\n" + labor_text
                        
                        neues_pool_exp = {
                            "titel": item['titel'],
                            "beschreibung": item.get('durchfuehrung', ''),
                            "material": kopiertes_material,
                            "image": None,
                            "autor": "KI-Inspirations-Forum",
                            "datum": datetime.date.today().strftime("%d.%m.%Y")
                        }
                        st.session_state.experimente_pool[ziel_stufe].append(neues_pool_exp)
                        
                        # Nachricht im Session State für das 8-Sekunden Pop-up sichern
                        st.session_state.move_success_msg = f"Verschoben: »{item['titel']}« befindet sich nun im Pool der {ziel_stufe}! (Dieser Hinweis verschwindet in 8 Sekunden)"
                        st.session_state.last_msg_time = datetime.datetime.now()
                        
                        # Aus der aktuellen Anzeige löschen
                        st.session_state.aktuelle_auswahl.remove(item)
                        if item in st.session_state.verfuegbare_inspirationen:
                            st.session_state.verfuegbare_inspirationen.remove(item)
                        
                        # Nachrücker wählen
                        nachruecker = [x for x in st.session_state.verfuegbare_inspirationen if x not in st.session_state.aktuelle_auswahl]
                        if nachruecker:
                            st.session_state.aktuelle_auswahl.append(random.choice(nachruecker))
                        elif len(st.session_state.verfuegbare_inspirationen) == 0:
                            st.session_state.verfuegbare_inspirationen = list(URSPRUENGLICHE_INSPIRATIONEN)
                        
                        if item_id in st.session_state.expanded_labor_details:
                            st.session_state.expanded_labor_details.remove(item_id)
                            
                        st.rerun()

# --- EXPERIMENTE-POOL ---
def experimente_pool_page():
    st.subheader("🧪 Zentraler Experimente-Pool")
    st.write("Verwalte hier die Standard-Experimente für die verschiedenen Klassenstufen (7-13).")
    
    for stufe in list(st.session_state.experimente_pool.keys()):
        if stufe not in st.session_state.show_add_form:
            st.session_state.show_add_form[stufe] = False
            
        with st.expander(f"🏫 {stufe}", expanded=False):
            st.markdown(f"### Experimente für die {stufe}")
            
            if not st.session_state.show_add_form[stufe]:
                if st.button("➕ Neues Experiment hinzufügen", key=f"btn_show_{stufe}"):
                    st.session_state.show_add_form[stufe] = True
                    st.rerun()
            else:
                if st.button("❌ Formular schließen", key=f"btn_hide_{stufe}"):
                    st.session_state.show_add_form[stufe] = False
                    st.rerun()
                
                with st.container(border=True):
                    st.markdown("**📝 Experiment-Details eingeben**")
                    exp_titel = st.text_input("Name des Experiments:", key=f"tit_{stufe}")
                    exp_beschreibung = st.text_area("Beschreibung / Durchführung:", key=f"besch_{stufe}")
                    exp_material = st.text_area("Benötigte Materialien & Geräte (Grobe und präzise Angaben):", key=f"mat_pool_{stufe}")
                    exp_bild = st.file_uploader("Bild / Skizze hinzufügen (optional):", type=["png", "jpg", "jpeg"], key=f"img_pool_{stufe}")
                    
                    if st.button("Experiment保存", key=f"save_pool_{stufe}"):
                        if exp_titel:
                            neues_exp = {
                                "titel": exp_titel,
                                "beschreibung": exp_beschreibung,
                                "material": exp_material,
                                "image": exp_bild.getvalue() if exp_bild else None,
                                "autor": st.session_state.user_name,
                                "datum": datetime.date.today().strftime("%d.%m.%Y")
                            }
                            st.session_state.experimente_pool[stufe].append(neues_exp)
                            st.session_state.show_add_form[stufe] = False 
                            st.success(f"'{exp_titel}' wurde zur {stufe} hinzugefügt!")
                            st.rerun()
                        else:
                            st.error("Bitte gib mindestens einen Namen für das Experiment ein.")
            
            st.write("---")
            
            if not st.session_state.experimente_pool[stufe]:
                st.info("Noch keine Experimente für diese Klassenstufe hinterlegt.")
            else:
                for idx, exp in enumerate(st.session_state.experimente_pool[stufe]):
                    exp_id = f"{stufe}_{idx}"
                    
                    with st.container(border=True):
                        c_title, c_btn, c_del = st.columns([3, 1.5, 0.5])
                        c_title.markdown(f"**🧪 {exp['titel']}**")
                        
                        is_expanded = exp_id in st.session_state.expanded_experiments
                        btn_label = "🔼 Details ausblenden" if is_expanded else "👁️ Details anzeigen"
                        
                        if c_btn.button(btn_label, key=f"toggle_details_{exp_id}"):
                            if is_expanded:
                                st.session_state.expanded_experiments.remove(exp_id)
                            else:
                                st.session_state.expanded_experiments.add(exp_id)
                            st.rerun()
                            
                        if c_del.button("🗑️", key=f"del_exp_{exp_id}"):
                            st.session_state.experimente_pool[stufe].pop(idx)
                            if exp_id in st.session_state.expanded_experiments:
                                st.session_state.expanded_experiments.remove(exp_id)
                            st.rerun()
                        
                        if is_expanded:
                            st.divider()
                            st.caption(f"Erstellt von {exp['autor']} am {exp['datum']}")
                            
                            if exp['material']: 
                                st.markdown(f"**Materialien & Spezifikationen:**\n{exp['material']}")
                            if exp['beschreibung']: 
                                st.markdown(f"**Durchführung:**\n{exp['beschreibung']}")
                            if exp.get('image'): 
                                st.image(exp['image'], caption=f"Abbildung zu: {exp['titel']}", width=300)
                            
                            # Freigabe in einen Unterordner
                            st.markdown("---")
                            st.markdown("🌐 **Dieses Experiment in einen Unterordner einer Klasse freigeben**")
                            if not st.session_state.cloud_klassen:
                                st.warning("Erstelle zuerst eine Klasse im Klassen-Bereich, um Experimente zuzuweisen.")
                            else:
                                ziel_kl = st.selectbox("Ziel-Klasse wählen:", list(st.session_state.cloud_klassen.keys()), key=f"sel_kl_{exp_id}")
                                vorhandene_ordner = list(st.session_state.cloud_klassen[ziel_kl].get("folders", {}).keys())
                                
                                if not vorhandene_ordner:
                                    st.error(f"Die Klasse '{ziel_kl}' hat noch keine Unterordner. Bitte erstelle zuerst einen Unterordner in der Klassenverwaltung.")
                                else:
                                    ziel_folder = st.selectbox("Ziel-Unterordner wählen:", vorhandene_ordner, key=f"sel_folder_{exp_id}")
                                    
                                    if st.button("🚀 Experiment in Unterordner anlegen", key=f"pub_{exp_id}"):
                                        doc_content = f"### 📋 Versuchsvorschrift: {exp['titel']}\n\n"
                                        if exp['material']:
                                            doc_content += f"**Benötigte Materialien:**\n{exp['material']}\n\n"
                                        if exp['beschreibung']:
                                            doc_content += f"**Durchführung:**\n{exp['beschreibung']}\n"
                                        
                                        file_entry = {
                                            "filename": f"🔬 Vorschrift_{exp['titel']}.md",
                                            "content": doc_content,
                                            "image_data": exp.get('image')
                                        }
                                        
                                        st.session_state.cloud_klassen[ziel_kl]["folders"][ziel_folder].insert(0, file_entry)
                                        st.success(f"Das Experiment wurde erfolgreich im Unterordner '{ziel_folder}' angelegt und das Bild ist nun für Schüler sichtbar!")

# --- 5. ID-CHECK, QR-CODE SCANNER & SICHERHEITSHINWEISE ---
def id_and_safety_screen():
    if "safety_confirmed" not in st.session_state:
        st.session_state.safety_confirmed = False
    if "qr_id_value" not in st.session_state:
        st.session_state.qr_id_value = ""

    if not st.session_state.safety_confirmed:
        st.subheader("⚠️ Sicherheitshinweise & Proben-Erfassung")
        st.warning("""
        **Bevor du beginnst, bestätige bitte folgende Punkte:**
        * 🥼 Ich trage einen geschlossenen Laborkittel.
        * 🥽 Eine Schutzbrille ist aufgesetzt.
        * 🧤 Handschuhe liegen bei Bedarf bereit.
        * 🍱 Essen und Trinken sind vom Arbeitsplatz entfernt.
        """)
        
        # QR-Code Scanner Option am Anfang einfügen
        with st.expander("📷 Proben-ID per QR-Code einscannen", expanded=False):
            st.write("Halte den QR-Code deiner Probe vor die Kamera:")
            try:
                scanned_qr = st_qrcode_scanner(key="qr_scanner_setup")
                if scanned_qr:
                    st.session_state.qr_id_value = str(scanned_qr)
                    st.success(f"QR-Code erfolgreich erkannt! ID: {st.session_state.qr_id_value}")
            except NameError:
                st.info("Der QR-Code Scanner lädt. Bitte stelle sicher, dass 'streamlit-qrcode-scanner' installiert ist.")

        c1, c2 = st.columns(2)
        # Vorausfüllen der ID, falls ein QR-Code gescannt wurde
        p_id = c1.text_input("Proben-ID:", value=st.session_state.qr_id_value, key="setup_id")
        p_exp = c2.text_input("Versuchsname:", key="setup_exp")
        
        if st.button("✅ Ich bin bereit und geschützt"):
            if p_id and p_exp:
                st.session_state.current_id = p_id
                st.session_state.current_exp = p_exp
                st.session_state.safety_confirmed = True
                st.session_state.qr_id_value = "" # Zurücksetzen für das nächste Mal
                st.rerun()
            else:
                st.error("Bitte ID und Versuch angeben.")
    else:
        st.session_state.active_view = "Analyse"
        st.rerun()

# --- 6. ANALYSE FORMULAR ---
def protokoll_formular(edit_data=None):
    p_id = edit_data["id"] if edit_data else st.session_state.get("current_id")
    p_exp = edit_data["exp"] if edit_data else st.session_state.get("current_exp")
    
    if edit_data and st.session_state.temp_image is None and st.session_state.edit_index is not None:
        st.session_state.temp_image = edit_data.get("image")

    st.markdown(f"### 🧪 Analyse: {p_exp} (ID: {p_id})")
    
    y = edit_data if edit_data else {}
    
    schueler_namen = st.text_input("Name der beteiligten Schüler:", value=y.get("schueler_namen", ""))
    
    default_date = datetime.date.today()
    if y.get("exp_datum"):
        try:
            default_date = datetime.datetime.strptime(y.get("exp_datum"), "%d.%m.%Y").date()
        except:
            pass
    exp_datum = st.date_input("Datum des Experimentes:", value=default_date).strftime("%d.%m.%Y")
    
    gruppe = st.text_input("Gruppe:", value=y.get("gruppe", ""))
    
    materialien = st.text_area("Materialien / Geräte:", value=y.get("materialien", ""))
    chemikalien = st.text_area("Chemikalien / Proben:", value=y.get("chemikalien", ""))
    durchfuehrung = st.text_area("Durchführung:", value=y.get("durchfuehrung", ""))
    hypo = st.text_area("Hypothese:", value=y.get("hypothese", ""))
    
    st.write("#### 1. Stoffklassifizierung")
    kategorie = st.selectbox("Hauptgruppe:", ["Bitte wählen", "Organisch", "Anorganisch", "Biologisch"], 
                             index=["Bitte wählen", "Organisch", "Anorganisch", "Biologisch"].index(y.get("stoff_info", "Bitte wählen")))
    
    selected_subs = []
    if kategorie != "Bitte wählen":
        st.write(f"Passende Untergruppen für **{kategorie}**:")
        options = {
            "Anorganisch": ["Säure", "Base", "Salz", "Oxid", "Metall", "Nichtmetall"],
            "Organisch": ["Kohlenwasserstoff", "Alkohol", "Kohlenhydrate", "Lipide (Fette)", "Proteine", "Carbonsäure"],
            "Biologisch": ["Zelle", "Gewebe", "Nucleinsäuren (DNA/RNA)", "Enzyme", "Pflanzlich/Tierisch", "Bakteriell/Viral"]
        }
        current_options = options.get(kategorie, [])
        old_subs = y.get("sub_info", [])
        
        cols = st.columns(3)
        for i, opt in enumerate(current_options):
            if cols[i % 3].checkbox(opt, value=(opt in old_subs), key=f"sub_{opt}"):
                selected_subs.append(opt)

    st.write("#### 📸 Foto-Dokumentation")
    img_input = st.camera_input("Foto aufnehmen")
    
    if img_input: st.session_state.temp_image = img_input
    if st.session_state.temp_image:
        st.image(st.session_state.temp_image, width=300)
        if st.button("🗑️ Foto entfernen"):
            st.session_state.temp_image = None
            st.rerun()

    st.write("#### 📝 Beobachtungen")
    obs_optik = st.text_area("Optik (Aussehen, Farbe, Zustand):", value=y.get("obs_optik", ""))
    obs_geruch = st.text_area("Geruch:", value=y.get("obs_geruch", ""))
    obs_verhalten = st.text_area("Verhalten (Reaktionen, Veränderungen):", value=y.get("obs_verhalten", ""))
    
    st.write("#### 📊 Messergebnisse")
    
    # 1. Temperatur
    no_temp = st.checkbox("Temperatur nicht messen/angeben", value=y.get("no_temp", False))
    mess_temp = "Nicht gemessen"
    if not no_temp:
        mess_temp = st.text_input("Temperatur (z.B. in °C):", value=y.get("mess_temp", "") if y.get("mess_temp") != "Nicht gemessen" else "")

    # 2. pH-Wert
    no_ph = st.checkbox("pH-Wert nicht messen/angeben", value=y.get("no_ph", False))
    mess_ph = "Nicht gemessen"
    if not no_ph:
        mess_ph = st.text_input("pH-Wert:", value=y.get("mess_ph", "") if y.get("mess_ph") != "Nicht gemessen" else "")

    # 3. Masse
    no_masse = st.checkbox("Masse nicht messen/angeben", value=y.get("no_masse", False))
    mess_masse = "Nicht gemessen"
    if not no_masse:
        mess_masse = st.text_input("Masse (z.B. in g):", value=y.get("mess_masse", "") if y.get("mess_masse") != "Nicht gemessen" else "")

    # 4. Volumen
    no_volumen = st.checkbox("Volumen nicht messen/angeben", value=y.get("no_volumen", False))
    mess_volumen = "Nicht gemessen"
    if not no_volumen:
        mess_volumen = st.text_input("Volumen (z.B. in ml):", value=y.get("mess_volumen", "") if y.get("mess_volumen") != "Nicht gemessen" else "")

    ausw = st.text_area("Auswertung:", value=y.get("ausw", ""))
    
    direkt_upload = False
    if st.session_state.get("selected_class"):
        direkt_upload = st.checkbox("📤 Direkt in die Klasse hochladen", value=True)
    
    if st.button("💾 Speichern"):
        ziel_klasse = st.session_state.get("selected_class") if direkt_upload else None
        
        protokoll = {
            "id": p_id, "exp": p_exp, "gruppe": gruppe, "hypothese": hypo,
            "schueler_namen": schueler_namen, "exp_datum": exp_datum,
            "materialien": materialien, "chemikalien": chemikalien, "durchfuehrung": durchfuehrung,
            "obs_optik": obs_optik, "obs_geruch": obs_geruch, "obs_verhalten": obs_verhalten,
            "no_temp": no_temp, "mess_temp": mess_temp,
            "no_ph": no_ph, "mess_ph": mess_ph,
            "no_masse": no_masse, "mess_masse": mess_masse,
            "no_volumen": no_volumen, "mess_volumen": mess_volumen,
            "obs": f"Optik: {obs_optik} | Geruch: {obs_geruch} | Verhalten: {obs_verhalten}",
            "ausw": ausw, "image": st.session_state.temp_image,
            "stoff_info": kategorie, "sub_info": selected_subs,
            "user": st.session_state.user_name, "date": datetime.date.today().strftime("%d.%m.%Y"),
            "klasse": ziel_klasse
        }
        if st.session_state.edit_index is not None:
            st.session_state.archiv[st.session_state.edit_index] = protokoll
            st.session_state.edit_index = None
        else:
            st.session_state.archiv.append(protokoll)
        
        st.session_state.temp_image = None
        st.session_state.safety_confirmed = False
        st.session_state.active_view = "Archiv"
        st.rerun()

# --- 7. ARCHIV ---
def archiv_layout():
    st.subheader("📂 Archiv")
    
    # Filterung: Jeder Nutzer sieht im Archiv nur seine EIGENEN Einträge
    eigene_eintraege = [p for p in st.session_state.archiv if p['user'] == st.session_state.user_name]
    
    if not eigene_eintraege:
        st.info("Dein persönliches Archiv ist aktuell noch leer.")
    else:
        for i, p in enumerate(st.session_state.archiv):
            if p['user'] == st.session_state.user_name:
                with st.container(border=True):
                    st.write(f"**{p['exp']}** - {p['date']}")
                    if p.get("stoff_info") and p["stoff_info"] != "Bitte wählen":
                        st.caption(f"Klassifizierung: {p['stoff_info']} ({', '.join(p.get('sub_info', []))})")
                    
                    with st.expander("📄 Protokoll-Details einsehen"):
                        zeige_protokoll_details(p)
                    
                    c_edit, c_cloud = st.columns([1, 2])
                    if c_edit.button("✏️ Edit", key=f"ed_{i}"):
                        st.session_state.edit_index = i
                        st.session_state.temp_image = None
                        st.session_state.active_view = "Analyse"; st.rerun()
                    
                    if st.session_state.get("selected_class"):
                        if p.get("klasse") != st.session_state.selected_class:
                            if c_cloud.button("📤 In die Klasse laden", key=f"cloud_up_{i}"):
                                p["klasse"] = st.session_state.selected_class
                                st.success(f"Erfolgreich in Klasse {st.session_state.selected_class} geladen!")
                                st.rerun()
                        else:
                            c_cloud.markdown("✨ *Bereits in Klasse geladen*")
                    else:
                        c_cloud.caption("❌ Mit keiner Klasse verbunden")

# SIDEBAR
with st.sidebar:
    st.title("🧬 BioSnap")
    if st.session_state.logged_in:
        if st.button("📢 News"): st.session_state.active_view = "Ankündigungen"; st.rerun()
        if st.button("➕ Analyse"): 
            st.session_state.safety_confirmed = False
            st.session_state.active_view = "ID_Check"; st.rerun()
        if st.button("📂 Archiv"): st.session_state.active_view = "Archiv"; st.rerun()
        if st.button("🏫 Klassen"): st.session_state.active_view = "Cloud_Management"; st.rerun()
        
        if st.session_state.role == "Admin":
            if st.button("🧪 Experimente-Pool"): st.session_state.active_view = "Experimente_Pool"; st.rerun()
            if st.button("💡 Inspirationen"): st.session_state.active_view = "Inspirations_Forum"; st.rerun()
            
        if st.button("🚪 Logout"): st.session_state.logged_in = False; st.rerun()

# ROUTING
if not st.session_state.logged_in:
    login_module()
else:
    v = st.session_state.active_view
    if v == "Ankündigungen": 
        announcements_page()
    elif v == "ID_Check": 
        id_and_safety_screen()
    elif v == "Analyse":
        data = st.session_state.archiv[st.session_state.edit_index] if st.session_state.edit_index is not None else None
        protokoll_formular(data)
    elif v == "Archiv": 
        archiv_layout()
    elif v == "Cloud_Management": 
        cloud_management()
    elif v == "Experimente_Pool": 
        experimente_pool_page()
    elif v == "Inspirations_Forum": 
        inspirations_forum_page()