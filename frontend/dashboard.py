import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from PIL import Image
from datetime import datetime, timedelta
import io

# Configure page
st.set_page_config(
    page_title="Medicine Inventory System",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend API URL
API_URL = "http://localhost:5000/api"

# Enhanced Custom CSS with modern design
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Header Styles */
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        animation: fadeInDown 0.6s ease-out;
    }
    
    /* Card Styles */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        border-left: 4px solid #667eea;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
    
    /* Alert Boxes */
    .alert-box {
        padding: 1.2rem;
        border-radius: 10px;
        margin: 0.8rem 0;
        border-left: 5px solid;
        transition: all 0.3s ease;
        background: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .alert-box:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    }
    
    .alert-danger {
        border-left-color: #ff4757;
        background: linear-gradient(to right, #fff5f5 0%, white 100%);
    }
    
    .alert-warning {
        border-left-color: #ffa502;
        background: linear-gradient(to right, #fffbf0 0%, white 100%);
    }
    
    .alert-success {
        border-left-color: #2ed573;
        background: linear-gradient(to right, #f0fff4 0%, white 100%);
    }
    
    .alert-info {
        border-left-color: #3742fa;
        background: linear-gradient(to right, #f0f5ff 0%, white 100%);
    }
    
    /* Button Styles */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Input Styles */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stNumberInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e1e8ed;
        transition: border-color 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Sidebar Styles */
    .css-1d391kg {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Table Styles */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
    }
    
    /* Animation */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* Section Headers */
    .section-header {
        color: #2d3748;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid #667eea;
    }
    
    /* Info Box */
    .info-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #718096;
        padding: 2rem;
        margin-top: 3rem;
        border-top: 2px solid #e2e8f0;
    }
    
    /* Stats Number */
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        color: #667eea;
    }
    
    /* Badge */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 0.2rem;
    }
    
    .badge-success {
        background: #d4edda;
        color: #155724;
    }
    
    .badge-warning {
        background: #fff3cd;
        color: #856404;
    }
    
    .badge-danger {
        background: #f8d7da;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

# Helper functions
def get_dashboard_stats():
    """Fetch dashboard statistics"""
    try:
        response = requests.get(f"{API_URL}/dashboard-stats", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def get_all_medicines():
    """Fetch all medicines"""
    try:
        response = requests.get(f"{API_URL}/medicines", timeout=5)
        if response.status_code == 200:
            return pd.DataFrame(response.json())
        return pd.DataFrame()
    except:
        return pd.DataFrame()

def detect_medicine(image_file):
    """Detect medicine from image"""
    try:
        files = {'image': image_file}
        response = requests.post(f"{API_URL}/detect-medicine", files=files, timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def add_medicine(name, category, quantity, expiry_date, batch_number, image_file=None):
    """Add medicine to inventory"""
    try:
        data = {
            'name': name,
            'category': category,
            'quantity': quantity,
            'expiry_date': expiry_date,
            'batch_number': batch_number
        }
        
        files = {}
        if image_file:
            files['image'] = image_file
        
        response = requests.post(f"{API_URL}/add-medicine", data=data, files=files, timeout=10)
        return response.status_code == 200
    except:
        return False

def update_stock(medicine_id, quantity_change):
    """Update medicine stock"""
    try:
        data = {
            'medicine_id': medicine_id,
            'quantity_change': quantity_change
        }
        response = requests.post(f"{API_URL}/update-stock", json=data, timeout=5)
        return response.status_code == 200
    except:
        return False

def get_expiring_soon(days=60):
    """Get medicines expiring soon"""
    try:
        response = requests.get(f"{API_URL}/expiring-soon?days={days}", timeout=5)
        if response.status_code == 200:
            return pd.DataFrame(response.json())
        return pd.DataFrame()
    except:
        return pd.DataFrame()

def get_low_stock(threshold=10):
    """Get low stock medicines"""
    try:
        response = requests.get(f"{API_URL}/low-stock?threshold={threshold}", timeout=5)
        if response.status_code == 200:
            return pd.DataFrame(response.json())
        return pd.DataFrame()
    except:
        return pd.DataFrame()

def predict_demand(medicine_id, days_ahead=30):
    """Predict future demand"""
    try:
        data = {
            'medicine_id': medicine_id,
            'days_ahead': days_ahead
        }
        response = requests.post(f"{API_URL}/predict-demand", json=data, timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

# Sidebar navigation
st.sidebar.markdown("## 🏥 Navigation")
page = st.sidebar.radio(
    "",
    ["📊 Dashboard", "📸 Scan Medicine", "➕ Add Medicine", "📦 Inventory", "📈 Analytics", "🔔 Alerts"],
    label_visibility="collapsed"
)

# Extract page name without emoji
page_name = page.split(" ", 1)[1] if " " in page else page

# Main header
st.markdown('<div class="main-header">💊 Smart Medicine Inventory System</div>', unsafe_allow_html=True)

# ============================================
# PAGE 1: DASHBOARD
# ============================================
if page_name == "Dashboard":
    stats = get_dashboard_stats()
    medicines_df = get_all_medicines()
    
    if stats and not medicines_df.empty:
        # Display metrics in cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3 style='color: #667eea; margin: 0;'>Total Medicines</h3>
                <p class="stat-number">{stats['total_medicines']}</p>
                <p style='color: #718096; margin: 0;'>Active Items</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3 style='color: #48bb78; margin: 0;'>Total Stock</h3>
                <p class="stat-number">{stats['total_stock']}</p>
                <p style='color: #718096; margin: 0;'>Units Available</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            alert_color = "#f6ad55" if stats['expiring_soon'] > 0 else "#48bb78"
            st.markdown(f"""
            <div class="metric-card">
                <h3 style='color: {alert_color}; margin: 0;'>Expiring Soon</h3>
                <p class="stat-number">{stats['expiring_soon']}</p>
                <p style='color: #718096; margin: 0;'>⚠️ Next 60 Days</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            alert_color = "#fc8181" if stats['low_stock_count'] > 0 else "#48bb78"
            st.markdown(f"""
            <div class="metric-card">
                <h3 style='color: {alert_color}; margin: 0;'>Low Stock</h3>
                <p class="stat-number">{stats['low_stock_count']}</p>
                <p style='color: #718096; margin: 0;'>📦 Need Reorder</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Charts section
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<h2 class="section-header">📦 Category Distribution</h2>', unsafe_allow_html=True)
            if stats['categories']:
                fig = px.pie(
                    names=list(stats['categories'].keys()),
                    values=list(stats['categories'].values()),
                    color_discrete_sequence=px.colors.sequential.Purples_r,
                    hole=0.4
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(
                    showlegend=True,
                    height=400,
                    margin=dict(t=0, b=0, l=0, r=0)
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown('<h2 class="section-header">📊 Stock Overview</h2>', unsafe_allow_html=True)
            category_stats = medicines_df.groupby('category').agg({
                'quantity': 'sum'
            }).reset_index().nlargest(5, 'quantity')
            
            fig = px.bar(
                category_stats,
                x='category',
                y='quantity',
                color='quantity',
                color_continuous_scale='Purples'
            )
            fig.update_layout(
                showlegend=False,
                height=400,
                xaxis_title="",
                yaxis_title="Total Stock",
                margin=dict(t=0, b=0, l=0, r=0)
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Quick Actions
        st.markdown('<h2 class="section-header">⚡ Quick Actions</h2>', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("📅 View Expiring", use_container_width=True):
                st.session_state.target_page = "Alerts"
                st.experimental_rerun()
        
        with col2:
            if st.button("📦 Check Stock", use_container_width=True):
                st.session_state.target_page = "Inventory"
                st.experimental_rerun()
        
        with col3:
            if st.button("➕ Add Medicine", use_container_width=True):
                st.session_state.target_page = "Add Medicine"
                st.experimental_rerun()
        
        with col4:
            if st.button("📈 View Analytics", use_container_width=True):
                st.session_state.target_page = "Analytics"
                st.experimental_rerun()
    
    else:
        st.markdown("""
        <div class="alert-box alert-danger">
            <h3>⚠️ Backend Connection Error</h3>
            <p>Unable to connect to the backend server. Please ensure:</p>
            <ul>
                <li>Flask server is running on port 5000</li>
                <li>Run: <code>python backend/app.py</code></li>
                <li>Database is initialized</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# ============================================
# PAGE 2: SCAN MEDICINE
# ============================================
elif page_name == "Scan Medicine":
    st.markdown('<h2 class="section-header">📸 Scan Medicine Package</h2>', unsafe_allow_html=True)
    st.write("Upload a clear image of the medicine package for automatic detection")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose an image",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a clear, well-lit image of the medicine package"
        )
        
        if uploaded_file:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)
            
            if st.button("🔍 Detect Medicine", type="primary", use_container_width=True):
                with st.spinner("🔄 Analyzing image..."):
                    uploaded_file.seek(0)
                    result = detect_medicine(uploaded_file)
                    
                    if result:
                        st.session_state.detection_result = result
                        st.success("✅ Detection complete!")
                        st.experimental_rerun()
                    else:
                        st.error("❌ Detection failed. Please try another image or check backend connection.")
    
    with col2:
        if 'detection_result' in st.session_state:
            result = st.session_state.detection_result
            
            st.markdown('<h3 class="section-header">🎯 Detection Results</h3>', unsafe_allow_html=True)
            
            confidence = result.get('confidence', 0) * 100
            medicine_name = result.get('medicine', 'Unknown')
            
            st.markdown(f"""
            <div class="alert-box alert-success">
                <h2 style='margin: 0; color: #2ed573;'>{medicine_name}</h2>
                <p style='font-size: 1.2rem; margin: 0.5rem 0;'>Confidence: <strong>{confidence:.1f}%</strong></p>
            </div>
            """, unsafe_allow_html=True)
            
            # Expiry information
            expiry_date = result.get('expiry_date')
            if expiry_date:
                expiry_status = result.get('expiry_status', {})
                status = expiry_status.get('status', 'unknown')
                days = expiry_status.get('days', 0)
                
                if status == 'expired':
                    alert_class = "alert-danger"
                    icon = "🚨"
                    message = f"EXPIRED {days} days ago!"
                elif status == 'expiring_soon':
                    alert_class = "alert-warning"
                    icon = "⏰"
                    message = f"Expires in {days} days"
                else:
                    alert_class = "alert-success"
                    icon = "✅"
                    message = f"Valid for {days} more days"
                
                st.markdown(f"""
                <div class="alert-box {alert_class}">
                    <strong>{icon} {message}</strong><br>
                    Expiry Date: {expiry_date}
                </div>
                """, unsafe_allow_html=True)
            
            # Alternative predictions
            st.markdown("**Alternative Predictions:**")
            top_3 = result.get('top_predictions', [])
            for i, (name, conf) in enumerate(top_3[:3], 1):
                st.write(f"{i}. {name} - {conf*100:.1f}%")
            
            # Add to inventory
            st.markdown('<h3 class="section-header">➕ Add to Inventory</h3>', unsafe_allow_html=True)
            
            with st.form("add_detected_medicine"):
                quantity = st.number_input("Quantity", min_value=1, value=10)
                batch_number = st.text_input("Batch Number", value=f"BATCH{datetime.now().strftime('%Y%m%d')}")
                category = st.selectbox(
                    "Category",
                    ["Pain Relief", "Antibiotic", "Antacid", "Diabetes", "Cholesterol", 
                     "Anti-inflammatory", "Antihistamine", "Other"]
                )
                
                submit = st.form_submit_button("Add to Inventory", type="primary", use_container_width=True)
                
                if submit:
                    success = add_medicine(
                        name=medicine_name,
                        category=category,
                        quantity=quantity,
                        expiry_date=expiry_date or "2025-12-31",
                        batch_number=batch_number
                    )
                    
                    if success:
                        st.success(f"✅ {medicine_name} added successfully!")
                        del st.session_state.detection_result
                        st.balloons()
                    else:
                        st.error("❌ Failed to add medicine")
        else:
            st.markdown("""
            <div class="info-box">
                <h3>📋 Instructions</h3>
                <ul>
                    <li>Upload a clear image of the medicine package</li>
                    <li>Ensure good lighting and focus</li>
                    <li>The medicine name should be visible</li>
                    <li>Click "Detect Medicine" to analyze</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

# ============================================
# PAGE 3: ADD MEDICINE
# ============================================
elif page_name == "Add Medicine":
    st.markdown('<h2 class="section-header">➕ Add New Medicine</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.form("add_medicine_form"):
            name = st.text_input("Medicine Name *", placeholder="e.g., Paracetamol 500mg")
            
            col_a, col_b = st.columns(2)
            with col_a:
                category = st.selectbox(
                    "Category *",
                    ["Pain Relief", "Antibiotic", "Antacid", "Diabetes", "Cholesterol", 
                     "Anti-inflammatory", "Antihistamine", "Cardiovascular", "Other"]
                )
            
            with col_b:
                quantity = st.number_input("Quantity *", min_value=1, value=10)
            
            col_c, col_d = st.columns(2)
            with col_c:
                expiry_date = st.date_input(
                    "Expiry Date *",
                    min_value=datetime.now(),
                    value=datetime.now() + timedelta(days=365)
                )
            
            with col_d:
                batch_number = st.text_input(
                    "Batch Number",
                    value=f"BATCH{datetime.now().strftime('%Y%m%d')}"
                )
            
            image_file = st.file_uploader("Medicine Image (Optional)", type=['jpg', 'jpeg', 'png'])
            
            submit = st.form_submit_button("➕ Add Medicine", type="primary", use_container_width=True)
            
            if submit:
                if name and category and quantity:
                    with st.spinner("Adding medicine..."):
                        success = add_medicine(
                            name=name,
                            category=category,
                            quantity=quantity,
                            expiry_date=expiry_date.strftime('%Y-%m-%d'),
                            batch_number=batch_number,
                            image_file=image_file
                        )
                        
                        if success:
                            st.success(f"✅ {name} added successfully!")
                            st.balloons()
                        else:
                            st.error("❌ Failed to add medicine. Check backend connection.")
                else:
                    st.error("❌ Please fill all required fields (*)")
    
    with col2:
        st.markdown("""
        <div class="info-box">
            <h3>📋 Guidelines</h3>
            <p><strong>Required Fields:</strong></p>
            <ul>
                <li>Medicine Name</li>
                <li>Category</li>
                <li>Quantity</li>
                <li>Expiry Date</li>
            </ul>
            <p><strong>Tips:</strong></p>
            <ul>
                <li>Include dosage in name</li>
                <li>Verify expiry dates</li>
                <li>Use clear images</li>
                <li>Keep batch numbers for tracking</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# ============================================
# PAGE 4: INVENTORY
# ============================================
elif page_name == "Inventory":
    st.markdown('<h2 class="section-header">📦 Complete Inventory</h2>', unsafe_allow_html=True)
    
    medicines_df = get_all_medicines()
    
    if not medicines_df.empty:
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("🔍 Search Medicine", placeholder="Type to search...")
        
        with col2:
            categories = ["All"] + sorted(medicines_df['category'].unique().tolist())
            category_filter = st.selectbox("Filter by Category", categories)
        
        with col3:
            sort_options = ["Name", "Quantity (Low to High)", "Quantity (High to Low)", "Expiry Date"]
            sort_by = st.selectbox("Sort by", sort_options)
        
        # Apply filters
        filtered_df = medicines_df.copy()
        
        if search_term:
            filtered_df = filtered_df[filtered_df['name'].str.contains(search_term, case=False, na=False)]
        
        if category_filter != "All":
            filtered_df = filtered_df[filtered_df['category'] == category_filter]
        
        # Apply sorting
        if sort_by == "Quantity (Low to High)":
            filtered_df = filtered_df.sort_values('quantity', ascending=True)
        elif sort_by == "Quantity (High to Low)":
            filtered_df = filtered_df.sort_values('quantity', ascending=False)
        elif sort_by == "Expiry Date":
            filtered_df = filtered_df.sort_values('expiry_date')
        else:
            filtered_df = filtered_df.sort_values('name')
        
        # Display count
        st.markdown(f"**Showing {len(filtered_df)} of {len(medicines_df)} medicines**")
        
        # Display table with styling
        display_df = filtered_df[['name', 'category', 'quantity', 'expiry_date', 'batch_number']].copy()
        display_df.columns = ['Medicine Name', 'Category', 'Stock', 'Expiry Date', 'Batch Number']
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=400
        )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Stock management
        st.markdown('<h2 class="section-header">📊 Update Stock</h2>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            selected_medicine = st.selectbox("Select Medicine", filtered_df['name'].tolist())
        
        with col2:
            quantity_change = st.number_input(
                "Quantity Change",
                min_value=-1000,
                max_value=1000,
                value=0,
                help="Negative for consumption, positive for addition"
            )
        
        with col3:
            st.write("")
            st.write("")
            if st.button("Update Stock", type="primary", use_container_width=True):
                if quantity_change != 0:
                    medicine_id = filtered_df[filtered_df['name'] == selected_medicine]['id'].values[0]
                    success = update_stock(medicine_id, quantity_change)
                    
                    if success:
                        st.success(f"✅ Stock updated for {selected_medicine}")
                        st.experimental_rerun()
                    else:
                        st.error("❌ Failed to update stock")
                else:
                    st.warning("⚠️ Please enter a non-zero quantity")
    
    else:
        st.markdown("""
        <div class="alert-box alert-info">
            <h3>📭 No Medicines in Inventory</h3>
            <p>Get started by adding medicines using the "Add Medicine" page or scanning medicine packages.</p>
        </div>
        """, unsafe_allow_html=True)

# ============================================
# PAGE 5: ANALYTICS
# ============================================
elif page_name == "Analytics":
    st.markdown('<h2 class="section-header">📈 Analytics & Predictions</h2>', unsafe_allow_html=True)
    
    medicines_df = get_all_medicines()
    
    if not medicines_df.empty:
        # Stock distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Top 10 Medicines by Stock")
            top_10 = medicines_df.nlargest(10, 'quantity')
            fig = px.bar(
                top_10,
                x='name',
                y='quantity',
                color='quantity',
                color_continuous_scale='Viridis',
                text='quantity'
            )
            fig.update_layout(
                xaxis_title="",
                yaxis_title="Stock Quantity",
                showlegend=False,
                height=400
            )
            fig.update_traces(textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 📉 Low Stock Items")
            low_stock = medicines_df.nsmallest(10, 'quantity')
            fig = px.bar(
                low_stock,
                x='name',
                y='quantity',
                color='quantity',
                color_continuous_scale='Reds',
                text='quantity'
            )
            fig.update_layout(
                xaxis_title="",
                yaxis_title="Stock Quantity",
                showlegend=False,
                height=400
            )
            fig.update_traces(textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
        
        # Demand Prediction
        st.markdown('<h2 class="section-header">🔮 Demand Prediction</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            selected_med = st.selectbox("Select Medicine for Prediction", medicines_df['name'].tolist())
        
        with col2:
            days_ahead = st.slider("Days Ahead", 7, 90, 30)
        
        if st.button("📊 Generate Prediction", type="primary", use_container_width=True):
            medicine_id = medicines_df[medicines_df['name'] == selected_med]['id'].values[0]
            
            with st.spinner("🔄 Generating prediction..."):
                prediction = predict_demand(medicine_id, days_ahead)
                
                if prediction:
                    st.success("✅ Prediction generated successfully")
                    
                    # Display metrics
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        avg_consumption = prediction['average_daily_consumption']
                        st.markdown(f"""
                        <div class="metric-card">
                            <h4 style='color: #667eea; margin: 0;'>Avg Daily Consumption</h4>
                            <p class="stat-number" style='font-size: 2rem;'>{avg_consumption:.1f}</p>
                            <p style='color: #718096; margin: 0;'>units/day</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        reorder_point = prediction['reorder_point']
                        st.markdown(f"""
                        <div class="metric-card">
                            <h4 style='color: #f6ad55; margin: 0;'>Reorder Point</h4>
                            <p class="stat-number" style='font-size: 2rem;'>{reorder_point}</p>
                            <p style='color: #718096; margin: 0;'>units</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col3:
                        total_predicted = sum(prediction['predictions'])
                        st.markdown(f"""
                        <div class="metric-card">
                            <h4 style='color: #48bb78; margin: 0;'>Total Demand</h4>
                            <p class="stat-number" style='font-size: 2rem;'>{int(total_predicted)}</p>
                            <p style='color: #718096; margin: 0;'>{days_ahead} days</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    # Plot prediction
                    dates = pd.date_range(start=datetime.now(), periods=days_ahead, freq='D')
                    pred_df = pd.DataFrame({
                        'Date': dates,
                        'Predicted Consumption': prediction['predictions']
                    })
                    
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=pred_df['Date'],
                        y=pred_df['Predicted Consumption'],
                        mode='lines+markers',
                        name='Predicted Demand',
                        line=dict(color='#667eea', width=3),
                        fill='tozeroy',
                        fillcolor='rgba(102, 126, 234, 0.1)'
                    ))
                    
                    fig.add_hline(
                        y=reorder_point,
                        line_dash="dash",
                        line_color="red",
                        annotation_text="Reorder Point",
                        annotation_position="right"
                    )
                    
                    fig.update_layout(
                        title=f"Demand Forecast: {selected_med}",
                        xaxis_title="Date",
                        yaxis_title="Units Consumed",
                        hovermode='x unified',
                        height=500
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Recommendations
                    current_stock = medicines_df[medicines_df['name'] == selected_med]['quantity'].values[0]
                    
                    st.markdown('<h3 class="section-header">💡 Recommendations</h3>', unsafe_allow_html=True)
                    
                    if current_stock < reorder_point:
                        st.markdown("""
                        <div class="alert-box alert-danger">
                            <h4>🚨 URGENT: Reorder Required</h4>
                            <p>Current stock is below the reorder point. Place an order immediately to avoid stockout.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    elif current_stock < total_predicted:
                        st.markdown("""
                        <div class="alert-box alert-warning">
                            <h4>⚠️ Stock May Run Out</h4>
                            <p>Current stock may not be sufficient for the forecast period. Consider reordering soon.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div class="alert-box alert-success">
                            <h4>✅ Stock is Adequate</h4>
                            <p>Current stock level is sufficient for the forecast period. No immediate action required.</p>
                        </div>
                        """, unsafe_allow_html=True)
                
                else:
                    st.error("❌ Unable to generate prediction. Ensure sufficient historical consumption data exists.")
        
        # Category Analysis
        st.markdown('<h2 class="section-header">📊 Category Analysis</h2>', unsafe_allow_html=True)
        
        category_stats = medicines_df.groupby('category').agg({
            'quantity': 'sum',
            'id': 'count'
        }).reset_index()
        category_stats.columns = ['Category', 'Total Stock', 'Medicine Count']
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=category_stats['Category'],
            y=category_stats['Total Stock'],
            name='Total Stock',
            marker_color='#667eea'
        ))
        fig.add_trace(go.Bar(
            x=category_stats['Category'],
            y=category_stats['Medicine Count'] * 10,  # Scale for visibility
            name='Medicine Count (×10)',
            marker_color='#764ba2'
        ))
        
        fig.update_layout(
            title="Stock Distribution by Category",
            xaxis_title="Category",
            yaxis_title="Quantity",
            barmode='group',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.markdown("""
        <div class="alert-box alert-info">
            <h3>📊 No Data Available</h3>
            <p>Add medicines to the inventory to view analytics and predictions.</p>
        </div>
        """, unsafe_allow_html=True)

# ============================================
# PAGE 6: ALERTS
# ============================================
elif page_name == "Alerts":
    st.markdown('<h2 class="section-header">🔔 Alerts & Notifications</h2>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["⏰ Expiring Soon", "📦 Low Stock", "📋 All Alerts"])
    
    with tab1:
        st.markdown("### Medicines Expiring Soon")
        
        days_filter = st.slider("Show medicines expiring within (days)", 7, 180, 60)
        expiring_df = get_expiring_soon(days_filter)
        
        if not expiring_df.empty:
            for idx, row in expiring_df.iterrows():
                try:
                    expiry_date = datetime.strptime(row['expiry_date'], '%Y-%m-%d')
                    days_left = (expiry_date - datetime.now()).days
                    
                    if days_left < 0:
                        alert_class = "alert-danger"
                        icon = "🚨"
                        status = "EXPIRED"
                    elif days_left < 30:
                        alert_class = "alert-danger"
                        icon = "⚠️"
                        status = "CRITICAL"
                    elif days_left < 60:
                        alert_class = "alert-warning"
                        icon = "⏰"
                        status = "WARNING"
                    else:
                        alert_class = "alert-info"
                        icon = "ℹ️"
                        status = "NOTICE"
                    
                    st.markdown(f"""
                    <div class="alert-box {alert_class}">
                        <strong>{icon} {row['name']}</strong> - <span class="badge badge-{'danger' if days_left < 30 else 'warning'}">{status}</span><br>
                        <p style='margin: 0.5rem 0;'>
                            Expires: <strong>{row['expiry_date']}</strong> ({abs(days_left)} days {'ago' if days_left < 0 else 'remaining'})<br>
                            Stock: {row['quantity']} units | Batch: {row['batch_number']}<br>
                            Category: {row['category']}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                except:
                    continue
        else:
            st.markdown("""
            <div class="alert-box alert-success">
                <h4>✅ All Clear</h4>
                <p>No medicines expiring in the selected period.</p>
            </div>
            """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown("### Low Stock Medicines")
        
        threshold = st.slider("Low stock threshold", 5, 50, 10)
        low_stock_df = get_low_stock(threshold)
        
        if not low_stock_df.empty:
            for idx, row in low_stock_df.iterrows():
                if row['quantity'] == 0:
                    alert_class = "alert-danger"
                    icon = "🚨"
                    status = "OUT OF STOCK"
                elif row['quantity'] < 5:
                    alert_class = "alert-danger"
                    icon = "⚠️"
                    status = "CRITICALLY LOW"
                else:
                    alert_class = "alert-warning"
                    icon = "📦"
                    status = "LOW STOCK"
                
                st.markdown(f"""
                <div class="alert-box {alert_class}">
                    <strong>{icon} {row['name']}</strong> - <span class="badge badge-{'danger' if row['quantity'] < 5 else 'warning'}">{status}</span><br>
                    <p style='margin: 0.5rem 0;'>
                        Current Stock: <strong>{row['quantity']} units</strong><br>
                        Category: {row['category']} | Expires: {row['expiry_date']}<br>
                        Batch: {row['batch_number']}
                    </p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="alert-box alert-success">
                <h4>✅ Stock Levels Adequate</h4>
                <p>All medicines are adequately stocked above the threshold.</p>
            </div>
            """, unsafe_allow_html=True)
    
    with tab3:
        st.markdown("### All System Alerts")
        
        try:
            response = requests.get(f"{API_URL}/alerts", timeout=5)
            if response.status_code == 200:
                alerts = response.json()
                
                if alerts:
                    for alert in alerts:
                        alert_type = alert.get('alert_type', 'info')
                        message = alert.get('message', 'No message')
                        created_at = alert.get('created_at', 'Unknown time')
                        
                        if 'expiry' in alert_type:
                            alert_class = "alert-danger"
                            icon = "⏰"
                        elif 'low_stock' in alert_type:
                            alert_class = "alert-warning"
                            icon = "📦"
                        else:
                            alert_class = "alert-info"
                            icon = "ℹ️"
                        
                        st.markdown(f"""
                        <div class="alert-box {alert_class}">
                            <strong>{icon} {message}</strong><br>
                            <small style='color: #718096;'>Created: {created_at}</small>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="alert-box alert-success">
                        <h4>✅ No Active Alerts</h4>
                        <p>System is operating normally with no alerts.</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.error("❌ Unable to fetch alerts from backend")
        except:
            st.error("❌ Connection error. Please check backend server.")

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div class="footer">
    <h3 style='color: #667eea; margin: 0;'>💊 Smart Medicine Inventory System</h3>
    <p style='margin: 0.5rem 0;'>Powered by Deep Learning & AI</p>
    <p style='font-size: 0.85rem; color: #a0aec0;'>
        Developed for Primary Healthcare Centers | © 2025
    </p>
</div>
""", unsafe_allow_html=True)