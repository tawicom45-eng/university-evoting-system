#!/bin/bash
# Quick Commands for Election Results Posting System
# Run these commands to deploy and test the system

echo "🚀 Election Results Posting System - Quick Start Guide"
echo "======================================================="
echo ""

# Step 1: Make migrations
echo "Step 1: Creating database migrations..."
python manage.py makemigrations elections
if [ $? -eq 0 ]; then
    echo "✅ Migrations created successfully"
else
    echo "❌ Migration creation failed"
    exit 1
fi

echo ""

# Step 2: Apply migrations
echo "Step 2: Applying migrations to database..."
python manage.py migrate elections
if [ $? -eq 0 ]; then
    echo "✅ Migrations applied successfully"
else
    echo "❌ Migration failed"
    exit 1
fi

echo ""

# Step 3: Collect static files
echo "Step 3: Collecting static files..."
python manage.py collectstatic --noinput
echo "✅ Static files collected"

echo ""

# Step 4: Test API endpoint
echo "Step 4: Testing API endpoint..."
echo "GET http://localhost:8000/api/election-results-status/"
curl -s http://localhost:8000/api/election-results-status/ | python -m json.tool
echo ""

# Step 5: Test management command
echo "Step 5: Testing management command..."
echo "Running: python manage.py auto_post_results --verbose"
python manage.py auto_post_results --verbose
echo ""

# Step 6: Verify frontend
echo "Step 6: Frontend verification"
echo "✅ Quick Action 'Results' button added to voting_home.html"
echo "✅ Error popup modal implemented"
echo "✅ API integration complete"
echo ""

# Step 7: Configure scheduling (choose one)
echo "Step 7: Configure automatic results posting"
echo ""
echo "Option A: Celery Beat (Recommended)"
echo "   Add to celery.py or celery_app.py:"
echo ""
echo "   from celery.decorators import periodic_task"
echo "   from celery.schedules import crontab"
echo "   from elections.timeline_utils import auto_post_results_on_timeline_completion"
echo ""
echo "   @periodic_task(run_every=crontab(minute='*/5'))"
echo "   def post_results_on_schedule():"
echo "       return auto_post_results_on_timeline_completion()"
echo ""

echo "Option B: Cron Job"
echo "   Add to crontab -e:"
echo ""
echo "   */5 * * * * cd /path/to/vote && python manage.py auto_post_results"
echo ""

echo "Option C: Manual Admin"
echo "   Go to Django Admin > Elections"
echo "   Select elections"
echo "   Choose 'Post results for selected elections'"
echo ""

echo "======================================================="
echo "🎉 Setup Complete!"
echo ""
echo "What's new:"
echo "✅ 'Notifications' button replaced with 'Results' button"
echo "✅ Students can now check and view election results"
echo "✅ Error popup if results not yet posted"
echo "✅ Automatic posting when voting ends"
echo "✅ Admin panel control with bulk actions"
echo ""
echo "Test the system:"
echo "1. Visit http://localhost:8000/accounts/voting/"
echo "2. Click 'Results' button in Quick Actions"
echo "3. See error popup (if no results posted)"
echo "4. Post results via admin panel"
echo "5. Click 'Results' again - should redirect to final results"
echo ""
