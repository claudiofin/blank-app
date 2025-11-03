"""
Dashboard Interattiva per l'Analisi Sociale di Torino
Basata sui dati raccolti dai feed RSS e elaborati da LLM

Installazione richiesta:
pip install streamlit pandas plotly psycopg2-binary folium streamlit-folium
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

# ============================================================================
# CONFIGURAZIONE PAGINA
# ============================================================================
st.set_page_config(
    page_title="Osservatorio Sociale Torino",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# FUNZIONI PER CARICARE DATI (da sostituire con connessione reale al DB)
# ============================================================================

@st.cache_data(ttl=300)  # Cache per 5 minuti
def load_data():
    """
    In produzione, questa funzione si collegherebbe a PostgreSQL:
    
    import psycopg2
    conn = psycopg2.connect(
        host="your-host",
        database="torino_news",
        user="your-user",
        password="your-password"
    )
    df = pd.read_sql("SELECT * FROM notizie_torino WHERE data_pubblicazione > NOW() - INTERVAL '90 days'", conn)
    """
    
    # DATI DI ESEMPIO (simulati per dimostrare la dashboard)
    # In produzione, cancella questa sezione e usa la query SQL sopra
    
    import numpy as np
    
    n_articoli = 500
    date_range = pd.date_range(end=datetime.now(), periods=n_articoli, freq='2H')
    
    macrocategorie = ['Mobilità e Trasporti', 'Sicurezza e Legalità', 'Economia e Lavoro', 
                      'Ambiente e Territorio', 'Welfare e Coesione Sociale', 'Abitare e Urbanistica',
                      'Sanità e Salute', 'Cultura e Istruzione', 'Politica e Istituzioni']
    
    categorie_map = {
        'Mobilità e Trasporti': ['Trasporto Pubblico', 'Mobilità Dolce', 'Traffico e Incidenti'],
        'Sicurezza e Legalità': ['Microcriminalità', 'Violenza di Genere', 'Sicurezza Stradale'],
        'Economia e Lavoro': ['Disoccupazione e Crisi', 'Scioperi', 'Start-up e Innovazione'],
        'Ambiente e Territorio': ['Qualità dell\'Aria', 'Gestione Rifiuti', 'Spazi Verdi'],
        'Welfare e Coesione Sociale': ['Povertà e Indigenza', 'Immigrazione e Integrazione', 'Servizi Sociali'],
        'Abitare e Urbanistica': ['Mercato Immobiliare', 'Case Popolari', 'Riqualificazione Urbana'],
        'Sanità e Salute': ['Ospedali', 'Liste d\'Attesa', 'Medicina Territoriale'],
        'Cultura e Istruzione': ['Eventi Culturali', 'Università', 'Scuola'],
        'Politica e Istituzioni': ['Comune di Torino', 'Regione Piemonte', 'Elezioni']
    }
    
    tag_problemi = ['Disoccupazione Giovanile', 'Ritardi TPL', 'Qualità Aria Scarsa', 
                    'Furti e Rapine', 'Caro Affitti', 'Liste d\'Attesa Sanità',
                    'Degrado Urbano', 'Traffico', 'Povertà', 'Violenza di Genere']
    
    fonti = ['Repubblica Torino', 'ANSA Piemonte', 'Torino Cronaca', 'TorinOggi', 
             'Tuttosport', 'Google News', 'La Stampa Torino']
    
    quartieri = ['Centro', 'Barriera di Milano', 'San Salvario', 'Lingotto', 
                 'Borgo San Paolo', 'Mirafiori', 'Aurora', 'Vanchiglia']
    
    circoscrizioni = [1, 2, 3, 4, 5, 6, 7, 8]
    
    # Genera dati simulati
    data = []
    for i in range(n_articoli):
        macro = np.random.choice(macrocategorie)
        cat = np.random.choice(categorie_map[macro])
        
        # Sentiment realistico: più negativo per certe categorie
        if 'Crisi' in cat or 'Criminalità' in cat or 'Disoccupazione' in cat:
            sentiment = np.random.uniform(-0.9, -0.3)
        elif 'Cultura' in macro or 'Innovazione' in cat:
            sentiment = np.random.uniform(0.2, 0.8)
        else:
            sentiment = np.random.uniform(-0.5, 0.5)
        
        data.append({
            'id_articolo': f'art_{i}',
            'data_pubblicazione': date_range[i],
            'fonte_testata': np.random.choice(fonti),
            'titolo_originale': f'Notizia esempio {i} - {cat}',
            'macrocategoria': macro,
            'categoria': cat,
            'sentiment_polarita': sentiment,
            'sentiment_categoria': 'Negativo' if sentiment < -0.3 else ('Positivo' if sentiment > 0.3 else 'Neutro'),
            'tag_problemi_sociali': [np.random.choice(tag_problemi) for _ in range(np.random.randint(1, 3))],
            'quartieri': [np.random.choice(quartieri)] if np.random.rand() > 0.3 else [],
            'circoscrizioni': [np.random.choice(circoscrizioni)] if np.random.rand() > 0.3 else [],
            'rilevanza_sociale': np.random.uniform(0.3, 1.0),
            'urgenza': np.random.choice(['Bassa', 'Media', 'Alta'], p=[0.5, 0.35, 0.15]),
            'organizzazioni': [{'nome': np.random.choice(['GTT', 'Comune di Torino', 'ASL', 'CGIL', 'Confesercenti']), 
                               'tipo': 'Istituzione'}] if np.random.rand() > 0.5 else []
        })
    
    df = pd.DataFrame(data)
    df['data_pubblicazione'] = pd.to_datetime(df['data_pubblicazione'])
    
    return df

# ============================================================================
# CARICAMENTO DATI
# ============================================================================
with st.spinner('📥 Caricamento dati in corso...'):
    df = load_data()

# ============================================================================
# SIDEBAR - FILTRI
# ============================================================================
st.sidebar.header("🔍 Filtri di Analisi")

# Filtro temporale
periodo_opzioni = {
    "Ultime 24 ore": 1,
    "Ultima settimana": 7,
    "Ultimo mese": 30,
    "Ultimi 3 mesi": 90,
    "Tutti i dati": None
}
periodo_selezionato = st.sidebar.selectbox(
    "Periodo temporale:",
    options=list(periodo_opzioni.keys()),
    index=2  # Default: ultimo mese
)

if periodo_opzioni[periodo_selezionato]:
    data_limite = datetime.now() - timedelta(days=periodo_opzioni[periodo_selezionato])
    df_filtered = df[df['data_pubblicazione'] >= data_limite].copy()
else:
    df_filtered = df.copy()

# Filtro macrocategoria
macrocategorie_disponibili = ['Tutte'] + sorted(df['macrocategoria'].unique().tolist())
macro_selezionata = st.sidebar.selectbox(
    "Macrocategoria:",
    options=macrocategorie_disponibili
)

if macro_selezionata != 'Tutte':
    df_filtered = df_filtered[df_filtered['macrocategoria'] == macro_selezionata]

# Filtro sentiment
sentiment_selezionato = st.sidebar.multiselect(
    "Sentiment:",
    options=['Positivo', 'Neutro', 'Negativo'],
    default=['Positivo', 'Neutro', 'Negativo']
)

df_filtered = df_filtered[df_filtered['sentiment_categoria'].isin(sentiment_selezionato)]

# Filtro circoscrizione
circoscrizioni_disponibili = ['Tutte'] + sorted([str(c) for c in df['circoscrizioni'].explode().dropna().unique()])
circo_selezionata = st.sidebar.selectbox(
    "Circoscrizione:",
    options=circoscrizioni_disponibili
)

if circo_selezionata != 'Tutte':
    circo_num = int(circo_selezionata)
    df_filtered = df_filtered[df_filtered['circoscrizioni'].apply(lambda x: circo_num in x if x else False)]

# Info dati filtrati
st.sidebar.markdown("---")
st.sidebar.metric("📊 Articoli analizzati", len(df_filtered))
st.sidebar.metric("📅 Ultimo aggiornamento", df['data_pubblicazione'].max().strftime("%d/%m/%Y %H:%M"))

# ============================================================================
# HEADER PRINCIPALE
# ============================================================================
st.title("📰 Osservatorio Sociale di Torino")
st.markdown("### Analisi in tempo reale delle notizie della città")

col1, col2, col3, col4 = st.columns(4)

with col1:
    sentiment_medio = df_filtered['sentiment_polarita'].mean()
    delta_sentiment = sentiment_medio - df['sentiment_polarita'].mean()
    st.metric(
        "😊 Sentiment Medio", 
        f"{sentiment_medio:.2f}",
        delta=f"{delta_sentiment:.2f}",
        delta_color="normal"
    )

with col2:
    articoli_negativi = len(df_filtered[df_filtered['sentiment_categoria'] == 'Negativo'])
    perc_neg = (articoli_negativi / len(df_filtered) * 100) if len(df_filtered) > 0 else 0
    st.metric(
        "⚠️ Notizie Negative",
        f"{articoli_negativi}",
        delta=f"{perc_neg:.1f}%"
    )

with col3:
    urgenze_alte = len(df_filtered[df_filtered['urgenza'] == 'Alta'])
    st.metric(
        "🚨 Urgenze Alte",
        urgenze_alte
    )

with col4:
    rilevanza_media = df_filtered['rilevanza_sociale'].mean()
    st.metric(
        "🎯 Rilevanza Sociale",
        f"{rilevanza_media:.2f}"
    )

st.markdown("---")

# ============================================================================
# TAB NAVIGATION
# ============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Trend Temporali", 
    "🏷️ Analisi Tematiche", 
    "🗺️ Territorio", 
    "🔗 Attori Sociali",
    "📋 Dati Grezzi"
])

# ============================================================================
# TAB 1: TREND TEMPORALI
# ============================================================================
with tab1:
    st.header("📈 Andamento Temporale del Sentiment")
    
    # Raggruppa per giorno
    df_daily = df_filtered.groupby(df_filtered['data_pubblicazione'].dt.date).agg({
        'sentiment_polarita': 'mean',
        'id_articolo': 'count'
    }).reset_index()
    df_daily.columns = ['data', 'sentiment_medio', 'n_articoli']
    
    # Grafico linea doppia (sentiment + volume)
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df_daily['data'],
        y=df_daily['sentiment_medio'],
        name='Sentiment Medio',
        line=dict(color='#FF6B6B', width=3),
        yaxis='y'
    ))
    
    fig.add_trace(go.Bar(
        x=df_daily['data'],
        y=df_daily['n_articoli'],
        name='N° Articoli',
        marker=dict(color='#4ECDC4', opacity=0.3),
        yaxis='y2'
    ))
    
    fig.update_layout(
        title="Sentiment Medio e Volume di Notizie nel Tempo",
        xaxis=dict(title="Data"),
        yaxis=dict(
            title="Sentiment (-1 a +1)",
            side='left',
            range=[-1, 1]
        ),
        yaxis2=dict(
            title="N° Articoli",
            overlaying='y',
            side='right'
        ),
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Heatmap giorni/ore
    st.subheader("🕐 Distribuzione Oraria delle Notizie")
    
    df_filtered['giorno_settimana'] = df_filtered['data_pubblicazione'].dt.day_name()
    df_filtered['ora'] = df_filtered['data_pubblicazione'].dt.hour
    
    heatmap_data = df_filtered.groupby(['giorno_settimana', 'ora']).size().reset_index(name='count')
    heatmap_pivot = heatmap_data.pivot(index='giorno_settimana', columns='ora', values='count').fillna(0)
    
    # Ordina giorni
    giorni_ord = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    heatmap_pivot = heatmap_pivot.reindex([g for g in giorni_ord if g in heatmap_pivot.index])
    
    fig_heatmap = px.imshow(
        heatmap_pivot,
        labels=dict(x="Ora del Giorno", y="Giorno della Settimana", color="N° Articoli"),
        color_continuous_scale="YlOrRd",
        aspect="auto"
    )
    fig_heatmap.update_layout(height=300)
    
    st.plotly_chart(fig_heatmap, use_container_width=True)

# ============================================================================
# TAB 2: ANALISI TEMATICHE
# ============================================================================
with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Top 10 Macrocategorie")
        
        macro_counts = df_filtered['macrocategoria'].value_counts().head(10)
        
        fig_macro = px.bar(
            x=macro_counts.values,
            y=macro_counts.index,
            orientation='h',
            labels={'x': 'N° Articoli', 'y': 'Categoria'},
            color=macro_counts.values,
            color_continuous_scale='Viridis'
        )
        fig_macro.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_macro, use_container_width=True)
    
    with col2:
        st.subheader("😊 Sentiment per Macrocategoria")
        
        sentiment_by_macro = df_filtered.groupby('macrocategoria')['sentiment_polarita'].mean().sort_values()
        
        colors = ['#FF6B6B' if x < 0 else '#4ECDC4' for x in sentiment_by_macro.values]
        
        fig_sent = px.bar(
            x=sentiment_by_macro.values,
            y=sentiment_by_macro.index,
            orientation='h',
            labels={'x': 'Sentiment Medio', 'y': 'Categoria'},
            color=sentiment_by_macro.values,
            color_continuous_scale='RdYlGn',
            color_continuous_midpoint=0
        )
        fig_sent.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_sent, use_container_width=True)
    
    st.markdown("---")
    
    # Tag problemi sociali
    st.subheader("🏷️ Top 15 Problemi Sociali Più Discussi")
    
    # Explode lista di tag
    tags_exploded = df_filtered.explode('tag_problemi_sociali')
    tag_counts = tags_exploded['tag_problemi_sociali'].value_counts().head(15)
    
    fig_tags = px.bar(
        x=tag_counts.values,
        y=tag_counts.index,
        orientation='h',
        labels={'x': 'Frequenza', 'y': 'Problema Sociale'},
        color=tag_counts.values,
        color_continuous_scale='Reds'
    )
    fig_tags.update_layout(showlegend=False, height=500)
    st.plotly_chart(fig_tags, use_container_width=True)
    
    # Analisi urgenza
    st.subheader("🚨 Distribuzione per Urgenza")
    
    urgenza_counts = df_filtered['urgenza'].value_counts()
    
    fig_urgenza = px.pie(
        values=urgenza_counts.values,
        names=urgenza_counts.index,
        color=urgenza_counts.index,
        color_discrete_map={'Bassa': '#95E1D3', 'Media': '#F38181', 'Alta': '#AA4465'},
        hole=0.4
    )
    fig_urgenza.update_layout(height=350)
    st.plotly_chart(fig_urgenza, use_container_width=True)

# ============================================================================
# TAB 3: TERRITORIO
# ============================================================================
with tab3:
    st.header("🗺️ Analisi Territoriale")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📍 Top Quartieri nelle Notizie")
        
        quartieri_exploded = df_filtered.explode('quartieri')
        quartieri_counts = quartieri_exploded['quartieri'].value_counts().head(10)
        
        if len(quartieri_counts) > 0:
            fig_quartieri = px.bar(
                x=quartieri_counts.values,
                y=quartieri_counts.index,
                orientation='h',
                labels={'x': 'N° Citazioni', 'y': 'Quartiere'},
                color=quartieri_counts.values,
                color_continuous_scale='Blues'
            )
            fig_quartieri.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_quartieri, use_container_width=True)
        else:
            st.info("Nessun dato sui quartieri disponibile per il periodo selezionato")
    
    with col2:
        st.subheader("🏘️ Sentiment per Circoscrizione")
        
        # Explode circoscrizioni e calcola sentiment medio
        circo_exploded = df_filtered.explode('circoscrizioni').dropna(subset=['circoscrizioni'])
        
        if len(circo_exploded) > 0:
            circo_sentiment = circo_exploded.groupby('circoscrizioni')['sentiment_polarita'].mean().sort_index()
            
            fig_circo = px.bar(
                x=circo_sentiment.index.astype(str),
                y=circo_sentiment.values,
                labels={'x': 'Circoscrizione', 'y': 'Sentiment Medio'},
                color=circo_sentiment.values,
                color_continuous_scale='RdYlGn',
                color_continuous_midpoint=0
            )
            fig_circo.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_circo, use_container_width=True)
        else:
            st.info("Nessun dato sulle circoscrizioni disponibile per il periodo selezionato")
    
    # Mappa placeholder
    st.subheader("🗺️ Mappa Interattiva di Torino")
    st.info("🚧 In produzione, qui apparirà una mappa con Folium/Plotly che mostra:\n" + 
            "- Heatmap del sentiment per zona\n" +
            "- Marker per eventi/problemi specifici\n" +
            "- Layer per tipo di problema sociale")
    
    # Codice per mappa reale (da attivare con coordinate GPS reali):
    """
    import folium
    from streamlit_folium import st_folium
    
    m = folium.Map(location=[45.0703, 7.6869], zoom_start=12)
    
    # Aggiungi marker per ogni notizia con coordinate
    for idx, row in df_filtered[df_filtered['luoghi_normalizzati'].notna()].iterrows():
        for luogo in row['luoghi_normalizzati']:
            folium.CircleMarker(
                location=[luogo['lat'], luogo['lon']],
                radius=5,
                popup=row['titolo_originale'],
                color='red' if row['sentiment_categoria'] == 'Negativo' else 'green',
                fill=True
            ).add_to(m)
    
    st_folium(m, width=700, height=500)
    """

# ============================================================================
# TAB 4: ATTORI SOCIALI
# ============================================================================
with tab4:
    st.header("🔗 Analisi degli Attori Sociali")
    
    # Organizzazioni più citate
    st.subheader("🏢 Top 10 Organizzazioni Più Citate")
    
    org_exploded = df_filtered.explode('organizzazioni')
    org_exploded['org_nome'] = org_exploded['organizzazioni'].apply(lambda x: x['nome'] if isinstance(x, dict) else None)
    org_counts = org_exploded['org_nome'].value_counts().head(10)
    
    if len(org_counts) > 0:
        fig_org = px.bar(
            x=org_counts.values,
            y=org_counts.index,
            orientation='h',
            labels={'x': 'N° Citazioni', 'y': 'Organizzazione'},
            color=org_counts.values,
            color_continuous_scale='Purples'
        )
        fig_org.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_org, use_container_width=True)
        
        # Sentiment per organizzazione
        st.subheader("😊 Sentiment Associato alle Principali Organizzazioni")
        
        org_sentiment = org_exploded.groupby('org_nome')['sentiment_polarita'].mean().sort_values().head(10)
        
        fig_org_sent = px.bar(
            x=org_sentiment.values,
            y=org_sentiment.index,
            orientation='h',
            labels={'x': 'Sentiment Medio', 'y': 'Organizzazione'},
            color=org_sentiment.values,
            color_continuous_scale='RdYlGn',
            color_continuous_midpoint=0
        )
        fig_org_sent.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_org_sent, use_container_width=True)
    else:
        st.info("Nessuna organizzazione citata nel periodo selezionato")
    
    # Fonti più attive
    st.subheader("📰 Fonti Più Attive")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fonte_counts = df_filtered['fonte_testata'].value_counts().head(10)
        
        fig_fonti = px.pie(
            values=fonte_counts.values,
            names=fonte_counts.index,
            hole=0.3
        )
        fig_fonti.update_layout(height=400)
        st.plotly_chart(fig_fonti, use_container_width=True)
    
    with col2:
        fonte_sentiment = df_filtered.groupby('fonte_testata')['sentiment_polarita'].mean().sort_values()
        
        fig_fonte_sent = px.bar(
            x=fonte_sentiment.values,
            y=fonte_sentiment.index,
            orientation='h',
            labels={'x': 'Sentiment Medio', 'y': 'Fonte'},
            color=fonte_sentiment.values,
            color_continuous_scale='RdYlGn',
            color_continuous_midpoint=0
        )
        fig_fonte_sent.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_fonte_sent, use_container_width=True)

# ============================================================================
# TAB 5: DATI GREZZI
# ============================================================================
with tab5:
    st.header("📋 Esplora i Dati Grezzi")
    
    # Mostra statistiche
    st.subheader("📊 Statistiche Descrittive")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Totale Articoli", len(df_filtered))
        st.metric("Fonti Uniche", df_filtered['fonte_testata'].nunique())
    
    with col2:
        st.metric("Sentiment Min", f"{df_filtered['sentiment_polarita'].min():.2f}")
        st.metric("Sentiment Max", f"{df_filtered['sentiment_polarita'].max():.2f}")
    
    with col3:
        st.metric("Rilevanza Media", f"{df_filtered['rilevanza_sociale'].mean():.2f}")
        st.metric("Periodo Analisi", f"{(df_filtered['data_pubblicazione'].max() - df_filtered['data_pubblicazione'].min()).days} giorni")
    
    # Tabella interattiva
    st.subheader("🔍 Tabella Articoli")
    
    # Seleziona colonne da mostrare
    colonne_disponibili = ['data_pubblicazione', 'fonte_testata', 'titolo_originale', 
                          'macrocategoria', 'categoria', 'sentiment_categoria', 
                          'sentiment_polarita', 'urgenza', 'rilevanza_sociale']
    
    colonne_selezionate = st.multiselect(
        "Seleziona colonne da visualizzare:",
        options=colonne_disponibili,
        default=['data_pubblicazione', 'fonte_testata', 'titolo_originale', 
                'macrocategoria', 'sentiment_categoria']
    )
    
    if colonne_selezionate:
        df_display = df_filtered[colonne_selezionate].copy()
        df_display['data_pubblicazione'] = df_display['data_pubblicazione'].dt.strftime('%d/%m/%Y %H:%M')
        
        st.dataframe(
            df_display,
            use_container_width=True,
            height=400
        )
        
        # Download CSV
        csv = df_display.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Scarica CSV",
            data=csv,
            file_name=f"dati_torino_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.warning("Seleziona almeno una colonna da visualizzare")

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p><strong>Osservatorio Sociale di Torino</strong> | Dati aggiornati in tempo reale dai principali feed RSS della città</p>
    <p style='font-size: 0.8em;'>Dashboard sviluppata con Streamlit | Dati elaborati da Claude (Anthropic)</p>
</div>
""", unsafe_allow_html=True)