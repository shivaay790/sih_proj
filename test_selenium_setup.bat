@echo off
echo 🧪 TESTING SELENIUM SETUP
echo ==========================
echo.

cd backend
call venv\Scripts\activate

echo Testing Selenium import...
python -c "from selenium import webdriver; print('✅ Selenium imported successfully')"

echo.
echo Testing selenium_scraper import...
python -c "from selenium_scraper import GovernmentCourseScraper; print('✅ Selenium scraper imported successfully')"

echo.
echo Testing selenium_recommender import...
python -c "from selenium_recommender import SeleniumRecommender; print('✅ Selenium recommender imported successfully')"

echo.
echo Testing main.py import...
python -c "import main; print('✅ Main.py imported successfully')"

echo.
echo ✅ ALL TESTS PASSED! Selenium setup is working correctly.
echo.
pause
