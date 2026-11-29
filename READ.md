
# InventoryHub - Inventory Management System

## Project Description

InventoryHub is a full-stack inventory management application
designed to help businesses manage products and stock efficiently.

It connects the frontend and backend using RESTful APIs and JSON.

## Technologies Used

- HTML5
- CSS3
- JavaScript
- Python
- Flask
- SQLite
- JSON REST API

## Features

1. Add new products.
2. View all products.
3. Update product information.
4. Delete products.
5. Search products.
6. Track total inventory.
7. Monitor low stock.
8. Dashboard statistics.
9. API error handling.
10. Responsive user interface.

## Project Structure

InventoryHub/
- backend/
  - app.py
  - database.py
- frontend/
  - index.html
  - style.css
  - script.js
- tests/
  - test_api.py
- README.md
- requirements.txt

## Installation

Step 1: Clone the repository.

git clone YOUR_GITHUB_REPOSITORY_URL

Step 2: Open the project folder.

cd InventoryHub

Step 3: Install dependencies.

pip install -r requirements.txt

Step 4: Run the application.

cd backend

python app.py

Step 5: Open your browser.

http://127.0.0.1:5000

## Run Tests

Open the project root directory and execute:

python -m unittest discover -s tests -v

## API Endpoints

| Method | Endpoint | Description |
| GET | /api/products | Get all products |
| POST | /api/products | Add a product |
| PUT | /api/products/1 | Update a product |
| DELETE | /api/products/1 | Delete a product |
| GET | /api/dashboard | Dashboard statistics |
| GET | /api/health | API health check |

## Future Improvements

- User authentication.
- Admin dashboard.
- Product image upload.
- Inventory reports.
- Export data to Excel.

## Author

Basu Mishra

## License

This project is created for educational purposes.
