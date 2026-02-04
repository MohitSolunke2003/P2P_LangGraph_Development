import streamlit as st
import requests
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any

# ============================================================================
# CONFIGURATION
# ============================================================================
BACKEND_URL = "http://localhost:8000/chat/stream"

# Page config
st.set_page_config(
    page_title="AI Assistant - P2P System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern chat interface
st.markdown("""
<style>
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Chat message styling */
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 4px 18px;
        margin: 0.5rem 0;
        max-width: 80%;
        margin-left: auto;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .assistant-message {
        background: #f0f2f6;
        color: #1f2937;
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 18px 4px;
        margin: 0.5rem 0;
        max-width: 80%;
        margin-right: auto;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .status-message {
        background: #e0f2fe;
        color: #0369a1;
        padding: 0.75rem 1rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        font-size: 0.9rem;
        border-left: 4px solid #0ea5e9;
    }
    
    /* Product card styling */
    .product-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        transition: transform 0.2s;
    }
    
    .product-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Cart badge */
    .cart-badge {
        background: #ef4444;
        color: white;
        border-radius: 50%;
        padding: 0.25rem 0.5rem;
        font-size: 0.75rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "supervisor_state" not in st.session_state:
    st.session_state.supervisor_state = {
        "session_id": st.session_state.session_id,
        "cart": [],
        "ui_events": [],
        "error": None,
        "route": None
    }

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "is_processing" not in st.session_state:
    st.session_state.is_processing = False

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def add_message(role: str, content: Any, message_type: str = "text"):
    """Add a message to chat history"""
    st.session_state.chat_history.append({
        "role": role,
        "content": content,
        "type": message_type,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })

def render_message(message: Dict[str, Any]):
    """Render a chat message based on its type"""
    role = message["role"]
    content = message["content"]
    msg_type = message.get("type", "text")
    timestamp = message.get("timestamp", "")
    
    if role == "user":
        st.markdown(f"""
        <div class="user-message">
            <strong>You</strong> <span style="opacity: 0.7; font-size: 0.8rem;">{timestamp}</span><br>
            {content}
        </div>
        """, unsafe_allow_html=True)
    elif role == "assistant":
        if msg_type == "status":
            st.markdown(f"""
            <div class="status-message">
                <strong>🤖 Assistant</strong> <span style="opacity: 0.7; font-size: 0.8rem;">{timestamp}</span><br>
                {content}
            </div>
            """, unsafe_allow_html=True)
        elif msg_type == "product_results":
            st.markdown(f"""
            <div class="assistant-message">
                <strong>🤖 Assistant</strong> <span style="opacity: 0.7; font-size: 0.8rem;">{timestamp}</span><br>
            </div>
            """, unsafe_allow_html=True)
            # Product results will be rendered separately
        else:
            st.markdown(f"""
            <div class="assistant-message">
                <strong>🤖 Assistant</strong> <span style="opacity: 0.7; font-size: 0.8rem;">{timestamp}</span><br>
                {content}
            </div>
            """, unsafe_allow_html=True)

def render_product_results(data: List[Dict], meta: Dict = None):
    """Render product results in a nice format"""
    # Validate input
    if not data or len(data) == 0:
        st.info("No products found.")
        return
    
    if not isinstance(data, list):
        st.error(f"Invalid data type: expected list, got {type(data)}")
        return
    
    shown = meta.get("shown", len(data)) if meta else len(data)
    total = meta.get("total", shown) if meta else shown
    
    st.success(f"📦 Found {shown} product(s) out of {total} total")
    
    # Show summary info
    if total > shown:
        st.caption(f"Showing first {shown} products. Use filters to narrow your search.")
    
    st.markdown("---")
    
    # Display as cards
    for idx, product in enumerate(data[:10], 1):  # Limit to 10 for display
        # Add some spacing between products
        if idx > 1:
            st.markdown("<br>", unsafe_allow_html=True)
        
        with st.container():
            # Extract product information
            product_id = product.get("item_id", product.get("id", f"Product {idx}"))
            product_name = product.get("item_name", product.get("name", f"Product {product_id}"))
            item_code = product.get("item_code", "N/A")
            category = product.get("category", "")
            subcategory = product.get("subcategory", "")
            description = product.get("description", "")
            industry = product.get("industry", "")
            specifications = product.get("specifications", product.get("specs", []))
            
            # Create product card - expanded by default for first 3, collapsed for rest
            is_expanded = idx <= 3
            
            with st.expander(f"**{product_name}** (ID: {product_id})", expanded=is_expanded):
                # Basic Info
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Item Code:** {item_code if item_code else 'N/A'}")
                    if category:
                        st.markdown(f"**Category:** {category}")
                    if subcategory:
                        st.markdown(f"**Subcategory:** {subcategory}")
                with col2:
                    if industry:
                        st.markdown(f"**Industry:** {industry.title()}")
                
                # Description
                if description:
                    st.markdown(f"**Description:** {description}")
                
                # Specifications
                if specifications and isinstance(specifications, list):
                    st.markdown("**Specifications:**")
                    spec_cols = st.columns(min(len(specifications), 3))
                    for spec_idx, spec in enumerate(specifications):
                        col_idx = spec_idx % 3
                        with spec_cols[col_idx]:
                            if isinstance(spec, dict):
                                name = spec.get("name", "")
                                value = spec.get("value", "")
                                if name and value:
                                    st.caption(f"**{name}:** {value}")
                            else:
                                st.caption(str(spec))
                
                # Add to cart with quantity
                st.markdown("---")
                col_qty, col_btn1, col_btn2 = st.columns([2, 2, 2])
                with col_qty:
                    quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        max_value=100,
                        value=1,
                        key=f"qty_{product_id}_{idx}",
                        help="Enter quantity to add to cart"
                    )
                with col_btn1:
                    if st.button(f"➕ Add to Cart", key=f"add_{product_id}_{idx}", use_container_width=True):
                        if quantity > 1:
                            user_input = f"add {quantity} of item {product_id}"
                        else:
                            user_input = f"add item {product_id}"
                        st.session_state.pending_message = user_input
                        st.rerun()
                with col_btn2:
                    # Quick add buttons
                    if st.button(f"➕1", key=f"quick1_{product_id}_{idx}", use_container_width=True):
                        user_input = f"add item {product_id}"
                        st.session_state.pending_message = user_input
                        st.rerun()
                
                # Debug info (collapsible) - moved below buttons
                with st.expander("🔧 Debug Info", expanded=False):
                    # Remove embedding for cleaner display
                    debug_product = {k: v for k, v in product.items() if k != "embedding"}
                    st.json(debug_product)
            
            st.markdown("---")

def render_filter_suggestions(data: Dict[str, List[Dict]]):
    """Render filter suggestions"""
    st.markdown("### 🔍 Narrow Your Search")
    
    for facet_name, options in data.items():
        if not options:
            continue
        
        st.markdown(f"**{facet_name.title()}**")
        cols = st.columns(min(len(options), 4))
        
        for idx, opt in enumerate(options[:8]):  # Limit to 8 options
            col_idx = idx % 4
            with cols[col_idx]:
                value = opt.get("value", "")
                count = opt.get("count", 0)
                if st.button(f"{value} ({count})", key=f"filter_{facet_name}_{idx}", use_container_width=True):
                    # Apply filter
                    user_input = f"{facet_name}={value}"
                    st.session_state.pending_message = user_input
                    st.rerun()

def render_cart_view(cart: List[Dict], meta: Dict = None, message_timestamp: str = None):
    """Render cart as a formatted table/list"""
    if not cart or len(cart) == 0:
        st.info("🛒 Your cart is empty.")
        return
    
    # Show summary
    total_items = meta.get("total_items", sum(item.get("quantity", 0) for item in cart)) if meta else sum(item.get("quantity", 0) for item in cart)
    unique_items = meta.get("unique_items", len(cart)) if meta else len(cart)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Items", total_items)
    with col2:
        st.metric("Unique Items", unique_items)
    
    st.markdown("---")
    
    # Create a table-like display
    # Use timestamp or random suffix to make keys unique across multiple renders
    unique_suffix = message_timestamp or str(hash(str(cart)))[:8]
    
    for idx, item in enumerate(cart, 1):
        item_id = item.get("item_id", "Unknown")
        item_name = item.get("item_name", f"Item {item_id}")
        quantity = item.get("quantity", 0)
        
        # Create a card-like container for each item
        with st.container():
            col_name, col_qty, col_action = st.columns([3, 1, 1])
            
            with col_name:
                st.markdown(f"**{idx}. {item_name}**")
                st.caption(f"ID: {item_id}")
            
            with col_qty:
                st.markdown(f"**Quantity:**")
                st.markdown(f"### {quantity}")
            
            with col_action:
                st.markdown("<br>", unsafe_allow_html=True)  # Spacing
                # Make key unique by including timestamp/suffix
                button_key = f"cart_remove_{item_id}_{idx}_{unique_suffix}"
                if st.button("🗑️ Remove", key=button_key, use_container_width=True):
                    user_input = f"remove item {item_id}"
                    st.session_state.pending_message = user_input
                    st.rerun()
            
            if idx < len(cart):  # Don't add divider after last item
                st.markdown("---")

def render_cart():
    """Render cart sidebar"""
    cart = st.session_state.supervisor_state.get("cart", [])
    
    st.sidebar.markdown("### 🛒 Shopping Cart")
    
    if not cart:
        st.sidebar.info("Your cart is empty.")
        return
    
    total_items = sum(item.get("quantity", 0) for item in cart)
    st.sidebar.metric("Total Items", total_items)
    
    st.sidebar.markdown("---")
    
    for item in cart:
        with st.sidebar.container():
            col1, col2 = st.sidebar.columns([3, 1])
            with col1:
                item_id = item.get('item_id', 'Unknown')
                item_name = item.get('item_name', f'Item {item_id}')
                st.sidebar.write(f"**{item_name}**")
                st.sidebar.caption(f"ID: {item_id}")
            with col2:
                st.sidebar.write(f"**Qty: {item.get('quantity', 0)}**")
            
            if st.sidebar.button("Remove", key=f"remove_{item.get('item_id')}", use_container_width=True):
                user_input = f"remove item {item.get('item_id')}"
                st.session_state.pending_message = user_input
                st.rerun()
            
            st.sidebar.markdown("---")

# ============================================================================
# SIDEBAR
# ============================================================================
with st.sidebar:
    st.title("🤖 P2P AI Assistant")
    st.markdown("---")
    
    # Session info
    st.caption(f"Session ID: `{st.session_state.session_id[:8]}...`")
    
    # Clear chat button
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
    
    st.markdown("---")
    
    # Cart
    render_cart()
    
    st.markdown("---")
    
    # Debug info (collapsible)
    with st.expander("🔧 Debug Info"):
        st.json(st.session_state.supervisor_state)

# ============================================================================
# MAIN CHAT INTERFACE
# ============================================================================
st.title("🤖 AI Assistant")
st.caption("Ask me anything about products, search, or manage your cart!")

# Display chat history
chat_container = st.container()
with chat_container:
    if not st.session_state.chat_history:
        st.info("👋 Hello! I'm your AI Assistant. How can I help you today?")
        st.markdown("""
        **Try asking:**
        - "Search for laptops"
        - "Find products in electronics category"
        - "Add item 123 to cart"
        - "Show my cart"
        """)
    else:
        for message in st.session_state.chat_history:
            msg_type = message.get("type", "text")
            
            # Handle special message types BEFORE rendering the message
            if msg_type == "product_results":
                # Don't render a regular message for product results
                render_product_results(message.get("content", []), message.get("meta"))
            elif msg_type == "filter_suggestions":
                # Don't render a regular message for filter suggestions
                render_filter_suggestions(message.get("content", {}))
            elif msg_type == "cart_view":
                # Don't render a regular message for cart view
                render_cart_view(message.get("content", []), message.get("meta"), message.get("timestamp"))
            else:
                # Render regular messages (status, text)
                render_message(message)

# Chat input
st.markdown("---")

# Handle pending messages (from button clicks)
if "pending_message" in st.session_state:
    user_input = st.session_state.pending_message
    del st.session_state.pending_message
else:
    user_input = None

# Input form
with st.form("chat_form", clear_on_submit=True):
    col1, col2 = st.columns([5, 1])
    
    with col1:
        if user_input:
            input_text = st.text_input("Type your message...", value=user_input, key="chat_input")
        else:
            input_text = st.text_input("Type your message...", key="chat_input")
    
    with col2:
        submit_button = st.form_submit_button("Send", use_container_width=True)

# Process message
if submit_button and input_text.strip() and not st.session_state.is_processing:
    # Add user message to history
    add_message("user", input_text.strip())
    
    # Set processing flag
    st.session_state.is_processing = True
    
    # Prepare request
    payload = {
        "session_id": st.session_state.session_id,
        "message": input_text.strip(),
        "state": st.session_state.supervisor_state
    }
    
    # Create placeholder for streaming response
    response_placeholder = st.empty()
    current_response = {"type": "text", "content": ""}
    
    try:
        # Make request
        with requests.post(BACKEND_URL, json=payload, stream=True, timeout=30) as response:
            if response.status_code != 200:
                st.error(f"❌ Backend error: {response.status_code}")
                add_message("assistant", f"Error: Backend returned status {response.status_code}", "status")
            else:
                # Collect all events first, then process
                all_events = []
                final_state_received = None
                raw_lines = []
                
                # Process streaming response
                for line in response.iter_lines(decode_unicode=True):
                    raw_lines.append(line)
                    if not line or not line.startswith("data: "):
                        continue
                    
                    try:
                        event_data = line.replace("data: ", "")
                        event = json.loads(event_data)
                        
                        event_type = event.get("type")
                        
                        # Handle final_state separately
                        if event_type == "final_state":
                            final_state_received = event.get("state", {})
                            continue
                        
                        # Collect all other events
                        all_events.append(event)
                    
                    except json.JSONDecodeError as e:
                        # Debug: log JSON decode errors
                        # st.write(f"JSON decode error: {e}, line: {line[:100]}")
                        continue
                    except Exception as e:
                        st.warning(f"Error processing event: {str(e)}")
                        continue
                
                # Debug: Show if we got any data at all
                # if not all_events and not final_state_received:
                #     st.write(f"DEBUG: No events received. Raw lines: {len(raw_lines)}")
                #     if raw_lines:
                #         st.write(f"First few lines: {raw_lines[:3]}")
                
                # Process all collected events
                for event in all_events:
                    event_type = event.get("type")
                    
                    if event_type == "status":
                        add_message("assistant", event.get("data", ""), "status")
                    
                    elif event_type == "text":
                        add_message("assistant", event.get("data", ""), "text")
                    
                    elif event_type == "product_results":
                        product_data = event.get("data", [])
                        # Debug: Check if we have product data
                        if product_data:
                            msg = {
                                "role": "assistant",
                                "content": product_data,
                                "type": "product_results",
                                "timestamp": datetime.now().strftime("%H:%M:%S")
                            }
                            if "meta" in event:
                                msg["meta"] = event["meta"]
                            st.session_state.chat_history.append(msg)
                        else:
                            # If no products, add a message
                            add_message("assistant", "No products found.", "text")
                    
                    elif event_type == "filter_suggestions":
                        add_message(
                            "assistant",
                            event.get("data", {}),
                            "filter_suggestions"
                        )
                    
                    elif event_type == "cart_view":
                        cart_data = event.get("data", [])
                        msg = {
                            "role": "assistant",
                            "content": cart_data,
                            "type": "cart_view",
                            "timestamp": datetime.now().strftime("%H:%M:%S")
                        }
                        if "meta" in event:
                            msg["meta"] = event["meta"]
                        st.session_state.chat_history.append(msg)
                
                # Update state if received
                if final_state_received:
                    st.session_state.supervisor_state = final_state_received
                
                # Always rerun to update UI, even if no events (to clear processing state)
                st.rerun()
    
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Connection error: {str(e)}")
        add_message("assistant", f"Connection error. Please make sure the backend is running.", "status")
    
    finally:
        st.session_state.is_processing = False

# Show processing indicator
if st.session_state.is_processing:
    st.info("🔄 Processing your request...")

# Auto-scroll to bottom (using JavaScript via markdown)
st.markdown("""
<script>
    window.parent.postMessage({
        type: 'streamlit:setFrameHeight',
        height: document.body.scrollHeight
    }, '*');
</script>
""", unsafe_allow_html=True)
