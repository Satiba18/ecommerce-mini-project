# 🛍️ Satiba E-Store — Django + HTML + JS

A simple **E-commerce Mini Project** built using **Django REST Framework (backend)** and **HTML, CSS, JavaScript (frontend)**.  
It demonstrates product listing, cart management, user authentication (JWT), and payment flow integration (Razorpay test mode).

---

## 🚀 Features

- ✅ User Registration & Login (JWT Authentication)
- ✅ Product Listing & Product Detail View
- ✅ Add to Cart (Authenticated Users Only)
- ✅ Checkout & Payment Integration (Razorpay)
- ✅ Admin Panel for Managing Products
- ✅ Responsive Frontend with HTML + CSS + JS

---

## 🧩 Tech Stack

| Layer | Technology |
|-------|-------------|
| **Backend** | Django 5 + Django REST Framework (DRF) |
| **Frontend** | HTML, CSS, JavaScript |
| **Database** | MySQL |
| **Authentication** | JWT (SimpleJWT) |
| **Payment Gateway** | Razorpay (Test Mode) |

---

## 📂 Project Structure

ecommerce-mini-project/
│
├── backend/
│ ├── ecommerce/ # Django project (settings, URLs)
│ ├── api/ # Django app (models, serializers, views)
│ ├── media/ # Uploaded images (if any)
│ ├── venv/ # Virtual environment
│
├── frontend/
│ ├── assets/
│ │ ├── css/
│ │ ├── images/
│ │ │ ├── keyboard copy.jpg
│ │ │ ├── mouse.jpg
│ │ │ ├── tshirt.jpg
│ │ └── js/
│ │ └── auth.js
│ ├── index.html
│ ├── product-list.html
│ ├── product-detail.html
│ ├── cart.html
│ ├── checkout.html
│ ├── payment.html
│ ├── success.html
│ ├── failure.html
│ ├── login.html
│ ├── register.html
│
└── README.md

