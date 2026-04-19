from dotenv import load_dotenv
from db_helper import setup_database

# Load variables from .env into the system environment. Get the cookie values by browsing to http://bing.com/create
load_dotenv()
print("Loaded env")
# setup database
setup_database()
print(" Database setup")
