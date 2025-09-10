# 🍽️ Smart Canteen Web Application

A **minimal full-stack web application** designed to digitalize canteen operations with a seamless experience for both users and administrators.  

## ✨ Features

- 📋 User interface to browse the menu and place orders.  
- 🛠️ Admin panel to manage inventory and view customer orders.  
- 🗄️ Flask backend integrated with MySQL for data storage.  
- 🖼️ Image upload support for menu items.  

---

## 📂 Project Structure



```
smart-canteen/
│
├── app.py
├── db.py
├── requirements.txt
├── schema.sql
├── .env
├── uploads/           # Uploaded images
├── templates/         # HTML files
│   └── admin-login.html
│   ├── admin.html
│   ├── index.html
│   ├── orders.html 
│   ├── css/               # Stylesheets
│   ├── js/                # JS scripts
└── README.md

```


## Backend Setup

1) Create and populate environment variables:

    Copy `.env.example` to `.env` and set values.

    ```
    DB_HOST=127.0.0.1
    DB_PORT=3306
    DB_USER=root
    DB_PASSWORD=your_password
    DB_NAME=smart_canteen
    ADMIN_TOKEN=change_me_admin_token
    FLASK_ENV=development
    FLASK_RUN_PORT=5000
    ```

2) Create a virtual environment and install dependencies:

    ```bash
    python -m venv .venv
    . .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ```

3) Create the database (in MySQL) if it does not exist:

    ```sql
    CREATE DATABASE IF NOT EXISTS smart_canteen;
    ```

4) Initialize tables:

    ```bash
    python init_db.py
    ```

5) Start the backend server:

    ```bash
    python app.py
    ```

    The API will run on http://127.0.0.1:5000.  

## Frontend



Open the following files in your browser:

- `templates/index.html` → User interface
    
- `templates/orders.html` → User order history

- `templates/admin.html` → Admin dashboard

- `templates/admin-login.html` → Admin login page

> ⚡ Update API endpoint URLs in `js/app.js` and `js/admin.js` if backend host/port changes.

## API Overview

### **Public Endpoints**
- `GET /api/health` – health check
- `GET /api/menu` – list available items
- `POST /api/orders` – place an order
  
  Example request:
   ```
   {
  "customerName": "string",
  "items": [{"itemId": 1, "quantity": 2}]
  }
   ```

### **Admin endpoints (require header `x-admin-token: <ADMIN_TOKEN>`)**:
  - `GET /api/admin/items` – list all items
  - `POST /api/admin/items` – create item
  - `PUT /api/admin/items/<id>` – update item
  - `DELETE /api/admin/items/<id>` – delete item
  - `GET /api/admin/orders` – list orders with items

## Notes

- ✅ CORS enabled for local development.
- 🔒 For production, secure admin endpoints and implement robust validation.
- 🗂️ Uploaded images are stored in the uploads/ directory.




## 📜 License  
This project is licensed under the **MIT License** – free to use and modify.  





<div align="center">
<br>

**👨‍💻 Developed by **Vidhi Markana ☕****

🌟 Turning Ideas into Code | 🚀 Code into Reality | 💡 Reality into Innovation

</div>