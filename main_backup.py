
import streamlit as st
from userdata import (
    login, signup, get_details, place_order,
    update_details, update_password, delete_user,
    get_user_order_history
)
import pandas as pd
import time

st.set_page_config(
    page_title="Online Food Ordering System",
    page_icon="🍔",
    layout="wide"
)

headerSection = st.container()
mainSection = st.container()
loginSection = st.container()
logOutSection = st.container()
checkoutSection = st.container()


food_list = [None] * 9
qty_list = [None] * 9
amt_list = [None] * 9


def order_pressed(user_id, total_amt, paymentmethod, food_list, qty_list):
    if place_order(user_id, total_amt, paymentmethod, food_list, qty_list):
        st.session_state['checkout'] = True
        st.session_state['loggedIn'] = False
    else:
        st.error("Order could not be placed. Please try again.")


def show_checkout_page():
    with checkoutSection:
        my_bar = st.progress(0)

        for percent_complete in range(100):
            time.sleep(0.01)
            my_bar.progress(percent_complete + 1)

        st.success(
            f"Hey {st.session_state['details'][1]}, "
            "Your Order has been placed Successfully!"
        )

        st.balloons()

        st.subheader(
            f"Your Order will arrive at: "
            f"{st.session_state['details'][2]}"
        )

        st.subheader(
            f"Our rider will contact you at: "
            f"{st.session_state['details'][3]}"
        )


def update_user_details(user_id, email, name, address, number):
    if update_details(user_id, email, name, address, number):
        st.info("User Information Updated Successfully!")
        LoggedOut_Clicked()
    else:
        st.error("Error while updating information")


def update_user_password(user_id, password):
    if update_password(user_id, password):
        st.info("Password updated successfully!")
        LoggedOut_Clicked()
    else:
        st.error("Error while updating password")


def show_main_page():

    with mainSection:

        st.header(
            f"Welcome {st.session_state['details'][1]} 😎"
        )

        menu, cart, myaccount, order_tracking, order_history = st.tabs(
    [
        '🍽️ Food Menu',
        '🛒 My Cart',
        '👤 My Account',
        '🚚 Order Tracking',
        '📜 Order History'
    ]
)

       
         
        # FOOD MENU
        with menu:

            st.title("🍴 Our Delicious Food Menu")
            st.write("Choose your favourite food and enjoy!")

            food_items = [
                ("Pizza", "🍕", "Delicious cheesy pizza with fresh toppings.", 199, "pizza.jpg"),
                ("Burger", "🍔", "Tasty burger with fresh vegetables.", 99, "burger.jpg"),
                ("Noodles", "🍜", "Hot and delicious noodles.", 149, "noodles.jpg"),
                ("Chicken Biryani", "🍗", "Spicy and flavourful chicken biryani.", 180, None),
                ("Veg Fried Rice", "🍚", "Delicious fried rice with fresh vegetables.", 120, None),
                ("Chicken Noodles", "🍝", "Tasty chicken noodles with spices.", 160, None),
                ("Paneer Pizza", "🧀", "Cheesy pizza topped with fresh paneer.", 220, None),
                ("French Fries", "🍟", "Crispy and golden french fries.", 90, None),
                ("Chicken Burger", "🍔", "Juicy chicken burger with fresh toppings.", 149, None)
            ]

            for row_start in range(0, len(food_items), 3):

                cols = st.columns(3)

                for col_index, index in enumerate(
                    range(row_start, min(row_start + 3, len(food_items)))
                ):

                    name, emoji, description, price, image = food_items[index]

                    with cols[col_index]:

                        if image:
                            st.image(image, use_container_width=True)

                        st.subheader(f"{emoji} {name}")
                        st.write(description)
                        st.markdown(f"### ₹{price}")

                        if st.checkbox(
                            f"Order {name}",
                            key=f"food_{index}"
                        ):

                            quantity = st.number_input(
                                "Select Quantity",
                                min_value=1,
                                value=1,
                                key=f"qty_{index}"
                            )

                            food_list[index] = name.lower()
                            qty_list[index] = int(quantity)
                            amt_list[index] = int(quantity) * price
       
           
                
             
        # SHOPPING CART
        with cart:

            st.title("🛒 Your Shopping Cart")

            order = {
                'Food Name': food_list,
                'Quantity': qty_list,
                'Amount (₹)': amt_list
            }

            cart_df = pd.DataFrame(order)
            cart_final = cart_df.dropna()

            if cart_final.empty:

                st.info("Your cart is empty. Please select some food!")

            else:

                st.table(cart_final)

                total_amt = sum(
                    amt for amt in amt_list if amt is not None
                )

                total_item = [
                    food for food in food_list if food is not None
                ]

                total_qty = [
                    qty for qty in qty_list if qty is not None
                ]

                st.subheader(
                    f"Your Total Amount: ₹{total_amt}"
                )

                payment = st.selectbox(
                    "Choose Payment Method",
                    (
                        'Cash',
                        'UPI',
                        'Net Banking',
                        'Credit Card',
                        'Debit Card'
                    )
                )

                st.button(
                    "Place Your Order",
                    on_click=order_pressed,
                    args=(
                        st.session_state['details'][0],
                        total_amt,
                        payment,
                        total_item,
                        total_qty
                    )
                )
        # ORDER TRACKING
        with order_tracking:

            st.title("🚚 Track Your Order")

            user_id = st.session_state['details'][0]

            tracking_df = pd.DataFrame(
                get_user_order_history(user_id)
            )

            if tracking_df.empty:
                st.info("You have no orders to track.")

            else:
                order_ids = tracking_df['Order ID'].unique().tolist()

                selected_order = st.selectbox(
                    "Select Your Order ID",
                    order_ids,
                    key="tracking_order_id"
                )

                selected_order_df = tracking_df[
                    tracking_df['Order ID'] == selected_order
                ]

                st.subheader(f"Order #{selected_order}")
                st.table(selected_order_df)

                current_status = selected_order_df.iloc[0]['Order Status']

                status_steps = [
                    "Pending",
                    "Confirmed",
                    "Preparing",
                    "Out for Delivery",
                    "Delivered"
                ]

                st.subheader("📦 Order Progress")

                if current_status in status_steps:
                    current_index = status_steps.index(current_status)
                    progress_value = (current_index + 1) / len(status_steps)

                    st.progress(progress_value)

                    for index, status in enumerate(status_steps):
                        if index < current_index:
                            st.success(f"✓ {status}")
                        elif index == current_index:
                            st.info(f"📍 Current Status: {status}")
                        else:
                            st.write(f"○ {status}")
                else:
                    st.warning(f"Current Status: {current_status}")

        # ORDER HISTORY
        with order_history:

            st.title("📜 My Order History")

            user_id = st.session_state['details'][0]

            history_df = pd.DataFrame(
                get_user_order_history(user_id)
            )

            if history_df.empty:
                st.info("You have no previous orders.")
            else:
                st.write("Here are all your previous orders:")
                st.dataframe(
                    history_df,
                    use_container_width=True,
                    hide_index=True
                )

        # MY ACCOUNT
        with myaccount:

            st.title("👤 My Account")

            st.subheader("Update Your Details")

            up_email = st.text_input(
                "Email",
                value=str(st.session_state['details'][4])
            )

            up_name = st.text_input(
                "Name",
                value=str(st.session_state['details'][1])
            )

            up_address = st.text_input(
                "Address",
                value=str(st.session_state['details'][2])
            )

            up_number = st.text_input(
                "Phone Number",
                value=str(st.session_state['details'][3])
            )

            st.button(
                "Update User Details",
                on_click=update_user_details,
                args=(
                    st.session_state['details'][0],
                    up_email,
                    up_name,
                    up_address,
                    up_number
                )
            )

            st.divider()

            if st.checkbox("Do you want to change your password?"):

                st.subheader("Update Password")

                up_passw = st.text_input(
                    "New Password",
                    type="password",
                    key=256
                )

                up_conf_passw = st.text_input(
                    "Confirm New Password",
                    type="password",
                    key=257
                )

                if up_passw and up_passw == up_conf_passw:

                    st.button(
                        "Update Password",
                        on_click=update_user_password,
                        args=(
                            st.session_state['details'][0],
                            up_passw
                        )
                    )

                elif up_conf_passw:
                    st.warning("Password does not match!")

            st.divider()

            if st.checkbox("Do you want to delete your account?"):

                st.warning("Are you sure you want to delete your account?")

                st.button(
                    "DELETE MY ACCOUNT",
                    on_click=delete_user_show,
                    args=(st.session_state['details'][0],)
                )


def delete_user_show(user_id):

    delete_user(user_id)
    LoggedOut_Clicked()

    st.success("Account Deleted Successfully")


def LoggedOut_Clicked():

    st.session_state['loggedIn'] = False
    st.session_state['details'] = None
    st.session_state['checkout'] = False


def show_logout_page():

    loginSection.empty()

    with logOutSection:

        st.button(
            "Log Out",
            key="logout",
            on_click=LoggedOut_Clicked
        )


def LoggedIn_Clicked(email_id, password):

    if login(email_id, password):

        st.session_state['loggedIn'] = True
        st.session_state['details'] = get_details(email_id)

    else:

        st.session_state['loggedIn'] = False
        st.session_state['details'] = None

        st.error("Invalid Email or Password")


def signup_clicked(email, name, address, phnumber, sign_password):

    try:

        if signup(email, name, address, phnumber, sign_password):

            st.success("Signup Successful!")
            st.balloons()

    except Exception:

        st.warning("Email already exists or invalid details!")


def show_login_page():

    with loginSection:

        if st.session_state['loggedIn'] == False:

            login_tab, signup_tab = st.tabs(
                ["Login ✨", "Signup ❤️"]
            )

            with login_tab:

                st.subheader("Welcome Back! 🎉")

                email_id = st.text_input(
                    "Email Address",
                    placeholder="Enter your Email"
                )

                password = st.text_input(
                    "Password",
                    placeholder="Enter Password",
                    type="password"
                )

                st.button(
                    "Login",
                    on_click=LoggedIn_Clicked,
                    args=(email_id, password)
                )

            with signup_tab:

                st.subheader("Create Your Account 🫶")

                email = st.text_input(
                    "Email ID",
                    placeholder="Enter your Email-ID",
                    key=10
                )

                name = st.text_input(
                    "Name",
                    placeholder="Enter your Name",
                    key=9
                )

                address = st.text_input(
                    "Address",
                    placeholder="Enter your Address",
                    key=13
                )

                phnumber = st.text_input(
                    "Phone Number",
                    placeholder="Enter your Phone Number",
                    key=14
                )

                sign_password = st.text_input(
                    "Password",
                    placeholder="Enter Password",
                    type="password",
                    key=11
                )

                cnf_password = st.text_input(
                    "Confirm Password",
                    placeholder="Confirm your Password",
                    type="password",
                    key=12
                )

                if sign_password and sign_password == cnf_password:

                    st.button(
                        "Sign Up",
                        on_click=signup_clicked,
                        args=(
                            email,
                            name,
                            address,
                            phnumber,
                            sign_password
                        )
                    )

                elif cnf_password:

                    st.warning("Password does not match!")


# MAIN APPLICATION

with headerSection:

    st.title("🍔 Online Food Ordering System 😋")

    if 'loggedIn' not in st.session_state:
        st.session_state['loggedIn'] = False

    if 'checkout' not in st.session_state:
        st.session_state['checkout'] = False

    if 'details' not in st.session_state:
        st.session_state['details'] = None

    if st.session_state['loggedIn']:

        show_logout_page()
        show_main_page()

    elif st.session_state['checkout']:

        show_logout_page()
        show_checkout_page()

    else:

        show_login_page()


# HIDE DEFAULT STREAMLIT MENU

hide_st_style = """
<style>
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
"""

st.markdown(hide_st_style, unsafe_allow_html=True)
