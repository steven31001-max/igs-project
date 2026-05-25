# Shared custom styling for Gaming Intelligence Pro

GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Inter:wght@300;400;600&display=swap');

/* Main application layout adjustments */
html, body, [class*="css"] {
    font-family: 'Inter', 'Outfit', sans-serif;
    background-color: #0b0c10;
    color: #e5e9f0;
}

.stApp {
    background: radial-gradient(circle at top right, #1a1c23 0%, #0b0c10 80%);
}

/* Glassmorphism Card Style */
.glass-card {
    background: rgba(26, 28, 35, 0.65);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    transition: all 0.3s ease;
}

.glass-card:hover {
    border-color: rgba(0, 122, 255, 0.4);
    box-shadow: 0 8px 32px 0 rgba(0, 122, 255, 0.1);
    transform: translateY(-2px);
}

/* Category Badges */
.badge {
    display: inline-block;
    padding: 4px 10px;
    font-size: 0.75rem;
    font-weight: 600;
    border-radius: 20px;
    margin-right: 8px;
}

.badge-market {
    background-color: rgba(0, 122, 255, 0.15);
    color: #007aff;
    border: 1px solid rgba(0, 122, 255, 0.3);
}

.badge-legal {
    background-color: rgba(255, 59, 48, 0.15);
    color: #ff3b30;
    border: 1px solid rgba(255, 59, 48, 0.3);
}

.badge-competitor {
    background-color: rgba(255, 149, 0, 0.15);
    color: #ff9500;
    border: 1px solid rgba(255, 149, 0, 0.3);
}

.badge-crawler {
    background-color: rgba(52, 199, 89, 0.15);
    color: #34c759;
    border: 1px solid rgba(52, 199, 89, 0.3);
}

.badge-manual {
    background-color: rgba(142, 142, 147, 0.15);
    color: #8e8e93;
    border: 1px solid rgba(142, 142, 147, 0.3);
}

/* Custom Header with Gradient */
.gradient-header {
    background: linear-gradient(135deg, #007aff 0%, #00d4ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-family: 'Outfit', sans-serif;
    font-weight: 800;
}

/* Tab Active Customization */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: rgba(255, 255, 255, 0.03);
    padding: 6px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.05);
}

.stTabs [data-baseweb="tab"] {
    height: 38px;
    background-color: transparent;
    border-radius: 8px;
    color: #8e8e93;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stTabs [aria-selected="true"] {
    background-color: #007aff !important;
    color: #ffffff !important;
}

/* Mini stat cards inside dialogs/columns */
.stat-card {
    background: rgba(255, 255, 255, 0.03);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    border: 1px solid rgba(255, 255, 255, 0.05);
}

.stat-value {
    font-size: 1.8rem;
    font-weight: 800;
    color: #ffffff;
    font-family: 'Outfit', sans-serif;
}

.stat-label {
    font-size: 0.8rem;
    color: #8e8e93;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 4px;
}

/* Scrollbars custom styling */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}

::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.1);
}

::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.15);
    border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(255, 255, 255, 0.25);
}
</style>
"""
