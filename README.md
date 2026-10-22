# Hera's Store — Django E-commerce

Hera's Store is a Django-based e-commerce web application that allows customers to browse products, manage their shopping cart, submit delivery information, and complete payments through the SSLCOMMERZ Sandbox gateway.

## Features

- Product listing and product details
- Product categories and variants
- Variant-specific prices, colours, and stock
- Shopping cart and quantity updates
- Customer authentication
- Checkout and delivery address
- Order creation and order history
- SSLCOMMERZ Sandbox payment integration
- Payment validation before confirming orders
- Stock deduction after verified payment
- Django admin panel for management

## Technologies Used

- Python
- Django
- PostgreSQL
- HTML and CSS
- JavaScript
- SSLCOMMERZ Sandbox
- Git and GitHub

## Project Structure

```text
ecommerce/
├── accounts/
├── cart/
├── orders/
├── products/
├── templates/
├── static/
├── media/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The exact folders may vary depending on the current project structure.

## Requirements

- Python
- PostgreSQL
- pip
- Git

## Local Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ecommerce
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the actual repository URL.

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file based on `.env.example`.

Add your own Django secret key, PostgreSQL credentials, and SSLCOMMERZ Sandbox credentials. Never commit `.env` to GitHub.

Make sure the variable names match those used in `settings.py`.

### 5. Prepare the database

Create the PostgreSQL database and configure its credentials in `.env`.

Then run:

```powershell
python manage.py migrate
```

### 6. Create an administrator

```powershell
python manage.py createsuperuser
```

### 7. Start the development server

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Payment Testing

The project uses SSLCOMMERZ Sandbox for payment testing. Configure valid sandbox credentials before testing the payment flow.

Use sandbox test payment details supplied by SSLCOMMERZ. Do not use real customer payment information for testing.

Payment confirmation should rely on server-side gateway validation, not only on the browser redirect.

## Security Notes

- Keep `.env` and all real credentials private.
- Set `DEBUG=False` in production.
- Configure `ALLOWED_HOSTS` for the deployment domain.
- Use HTTPS in production.
- Never commit passwords, API secrets, or private keys.
- Configure production database credentials securely.

## Author

**Md Shawon Sikdar**

GitHub: https://github.com/mdshawon63

## Project Purpose

This project demonstrates practical Django development, database integration, product and cart management, order processing, and sandbox payment integration.
