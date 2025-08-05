@echo off
echo Running all tests for Gesture Controlled Media Player...
echo.

echo Testing camera and MediaPipe...
python test_camera.py

echo.
echo Testing media player functionality...
python test_media_player.py

echo.
echo All tests completed!
echo If all tests passed, you can run the application using run.bat
echo.
pause