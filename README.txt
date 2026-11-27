SJ RESTAURANT - MINI PROJECT
============================

TECHNOLOGIES
- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask REST API
- Database: SQLite

LOCAL SETUP (WINDOWS)
1. Install Python 3.10 or newer and Visual Studio Code.
2. Extract this folder.
3. Open the SJ-RESTAURANT folder in VS Code.
4. Open Terminal > New Terminal.
5. Create and activate a virtual environment:

   cd backend
   py -m venv venv
   venv\Scripts\activate

   If using PowerShell and activation is blocked, run:
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\Activate.ps1

6. Install backend packages:
   pip install -r requirements.txt

7. Start backend:
   python app.py

   API should run at http://127.0.0.1:5000
   Test API health at http://127.0.0.1:5000/api/health
   Menu API: http://127.0.0.1:5000/api/menu

8. Keep backend terminal running. Open a SECOND terminal in VS Code.
   From the project root, start a simple frontend server:

   py -m http.server 5500 --directory frontend

9. Open http://127.0.0.1:5500 in your browser.
   You can also use the VS Code Live Server extension.

TESTING
- Browse menu categories.
- Add food items to cart.
- Change item quantities.
- Enter name, phone and delivery address.
- Place an order.
- A success message with an order number should appear.
- Check http://127.0.0.1:5000/api/orders/1 (replace 1 with the order number).

DEPLOYMENT OVERVIEW
Backend (Render):
- Push the backend folder contents to a GitHub repository.
- Create a new Web Service on Render and connect the repository.
- Build command: pip install -r requirements.txt
- Start command: gunicorn app:app
- Copy the deployed backend URL.

Frontend (Netlify):
- In frontend/script.js, change API_BASE_URL to:
  "https://YOUR-BACKEND-NAME.onrender.com/api"
- Push frontend files to a GitHub repository or deploy the frontend folder to Netlify.
- Publish the frontend folder.
- Open the deployed site and test menu loading and order submission.

IMPORTANT DEPLOYMENT NOTE
SQLite is suitable for a college demonstration. On free hosting, its data may not be persistent across restarts/redeployments and multiple instances. For a long-term live service, use a managed database such as PostgreSQL. Update CORS to allow only your deployed frontend domain before public production use.

CUSTOMIZE BEFORE SUBMISSION
- Replace the sample address and email in index.html.
- Confirm menu items, prices and food images.
- Test the deployed frontend and backend.
- Take screenshots of homepage, menu, cart, successful order, and API health/menu responses.
