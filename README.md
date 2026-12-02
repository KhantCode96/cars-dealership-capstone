# Cars Dealership

Cars Dealership is an IBM Full-stack Development Capstone project for a national car retailer in the United States. The project is a web application for browsing dealership branches, filtering them by state, and reading customer reviews. Registered users can submit reviews, which the application analyzes for sentiment.

## Run the app
Use Python 3.12 and Node.js 22.

```sh
cd server/frontend
npm ci
npm run build
cd ..
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_cars
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` and choose **Browse dealerships**. Use **Register** for a reviewer account. Django Admin is available at `/admin/`.

For Node.js, MongoDB and Flask alongside Django, run `docker compose up --build` from the repository root and open port 8080. The standalone Django setup uses the same seed data, SQLite for submitted reviews and the same VADER sentiment classifier. Set `DEALER_SERVICE_URL` and `SENTIMENT_SERVICE_URL` to use separately hosted services.

## Verification and deployment
GitHub Actions checks the Python and Node.js code, builds React, tests Django and builds the Docker image. IBM Cloud Code Engine can build the root Dockerfile from this public repository on port 8080. See [deployment configuration](kubernetes/README.md) for runtime settings and Kubernetes instructions.

This project uses IBM Skills Network's [starter repository](https://github.com/ibm-developer-skills-network/xrwvm-fullstack_developer_capstone) and its course sample data. Staff names and contact details on the About and Contact pages are examples.
