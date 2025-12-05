ZebraStore (React + Flask)
Full‑stack ecommerce sample with a React frontend and Flask API backend.
Live app: https://zebra-store.net/
Backend (Render): https://zebrastore-api.onrender.com/
Monorepo layout
backend/ — Flask API (auth, products, orders, password reset, paymentgateway, cart)
zebrastore-frontend/ — React app (MUI, routing, API client)
render.yaml — Render service config
Tech stack
Frontend: React, React Router, MUI
Backend: Python, Flask, Gunicorn, Flask‑CORS
Package managers: npm, pip
Features
Auth: register, login, logout
Products: browse, search
Cart and checkout
Orders history
Admin product and order management
Password reset flow (request code + reset with code)
Screenshots
<img width="960" height="539" alt="added_to_cart_successfully" src="https://github.com/user-attachments/assets/b6e928a8-26c2-4d1a-9536-655cea72f152" />
<img width="960" height="540" alt="admin_dash_delete_product" src="https://github.com/user-attachments/assets/163d9569-3776-4991-ba1d-e98968bf30e8" />
<img width="960" height="540" alt="admin_dash_edit" src="https://github.com/user-attachments/assets/c4a0c0df-c920-45aa-a2ca-e77ea67de6da" />
<img width="960" height="540" alt="admin_dash_orderitem_details" src="https://github.com/user-attachments/assets/cb3b1fb7-a5d5-41f2-930b-ceadcabe0b21" />

<img width="960" height="540" alt="admin_dash_search_order" src="https://github.com/user-attachments/assets/451fd18d-5784-4ab8-a5dd-5f95481454c8" />

<img width="960" height="540" alt="admin_dash_update" src="https://github.com/user-attachments/assets/0fdd83c1-a962-4222-8a45-14fb04757215" />
<img width="960" height="540" alt="admin_dash_update_orderstatus" src="https://github.com/user-attachments/assets/875a12b0-871e-42c2-8ed7-6e91667f5e1b" />

<img width="960" height="540" alt="admin_login" src="https://github.com/user-attachments/assets/458e85b9-8762-402d-8668-183c4f018478" />
<img width="960" height="540" alt="admindashboard" src="https://github.com/user-attachments/assets/b0a148e3-40d2-4550-810d-7baab997c1c8" />
<img width="960" height="540" alt="after_login" src="https://github.com/user-attachments/assets/dda553e8-7987-43f7-843a-97dc8197a5be" />
<img width="960" height="540" alt="cart_page" src="https://github.com/user-attachments/assets/f78b6a23-a507-4406-8ce4-8a221cbf82b7" />
<img width="960" height="540" alt="checkoutpage" src="https://github.com/user-attachments/assets/15172dd6-6efc-4c9d-82ff-83ac7830d4c0" />
<img width="960" height="540" alt="forgotpassword" src="https://github.com/user-attachments/assets/a575995d-a767-43eb-ae13-4362f5a61176" />
<img width="955" height="540" alt="home_product_page" src="https://github.com/user-attachments/assets/48ded3cc-1385-4007-a78c-9793c0a994dd" />
<img width="960" height="538" alt="login_page" src="https://github.com/user-attachments/assets/c088498b-40c2-479b-860a-a62db17a9689" />
<img width="960" height="532" alt="login_to_add_to_cart" src="https://github.com/user-attachments/assets/7ae1e1ed-9caa-4a00-a195-063aefb3d6bc" />
<img width="960" height="540" alt="order_history" src="https://github.com/user-attachments/assets/fd649f37-80ab-4ce5-806c-f556ff3cd027" />
<img width="960" height="540" alt="payment_gateway" src="https://github.com/user-attachments/assets/3db2875b-0fcb-4792-ac20-e4f6c3e93895" />
<img width="960" height="540" alt="paymentcallback" src="https://github.com/user-attachments/assets/bc1e0c24-1b96-4c40-9181-1b74f45fa697" />
<img width="960" height="540" alt="register_page" src="https://github.com/user-attachments/assets/8c7726f6-54d1-4155-88a2-787c3422ce42" />
<img width="960" height="540" alt="reset_password" src="https://github.com/user-attachments/assets/399fbf33-bfd5-4a77-94fc-451316de25ae" />
<img width="960" height="540" alt="zebra_searchbar" src="https://github.com/user-attachments/assets/c55f2263-d251-468a-a2af-89538ed46634" />

Getting started (local)
Prerequisites:
Node 18+
Python 3.11+ (virtualenv recommended)
Clone:
git clone https://github.com/adegbite17/ZebraStore-API.git
cd ZebraStore-API
Backend
Using pip:
# create venv
python -m venv .venv
# activate (Windows)
.\.venv\Scripts\activate
# install deps
pip install -r requirements.txt
# set env (PowerShell)
$Env:FLASK_ENV="development"
# run
frontend: cd zebrastore-frontend
npm start
backend: root directory
python run.py
Default server runs on http://127.0.0.1:5000.
# .env.example
SQLALCHEMY_DATABASE_URI='uri'
SECRET_KEY='key'
FLUTTERWAVE_SECRET_KEY='key'
FLUTTERWAVE_PUBLIC_KEY='key'
FLUTTERWAVE_BASE_URL='url'
SQLALCHEMY_TRACK_MODIFICATIONS=False
JWT_SECRET_KEY='key'
JWT_HEADER_NAME='Authorization'
JWT_HEADER_TYPE= 'Bearer'
JWT_IDENTITY_CLAIM='sub'
SMTP_SERVER ='smtp.gmail.com'
FLASK_ENV='production'
SMTP_PORT=58790
EMAIL_USER ='email'
EMAIL_PASSWORD ='password'
ALLOWED_ORIGINS='url'
url='url'
Frontend
cd zebrastore-frontend
npm install
npm start
The app runs on http://localhost:3000.
Forgot‑password on Render free tier
Symptom in logs: Error sending email: [Errno 101] Network is unreachable and/or worker timeouts during /api/forgot-password.
Cause: Render free tier restricts outbound SMTP egress; direct SMTP (smtplib to ports 25/465/587) may fail intermittently or be blocked.
Status: The app works locally; in free tier production, email sending for forgot‑password is unreliable.
