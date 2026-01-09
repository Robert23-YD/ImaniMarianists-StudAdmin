# Deploy to Render - Free Tier Guide

This guide will walk you through deploying your Django Student Administration application to Render's free tier using PostgreSQL.

## Prerequisites

- A GitHub account with your code pushed to a repository
- A Render account (sign up at [render.com](https://render.com))

## Step 1: Prepare Your Repository

Ensure all deployment files are committed and pushed to GitHub:

```bash
git add .
git commit -m "Add Render deployment configuration"
git push origin main
```

## Step 2: Create PostgreSQL Database on Render

1. Log in to your [Render Dashboard](https://dashboard.render.com/)
2. Click **"New +"** button and select **"PostgreSQL"**
3. Configure the database:
   - **Name**: `student-admin-db` (or any name you prefer)
   - **Database**: `studentmonitor` (auto-generated)
   - **User**: `studentmonitor` (auto-generated)
   - **Region**: Choose the closest region to you
   - **PostgreSQL Version**: 16 (or latest)
   - **Plan**: **Free**
4. Click **"Create Database"**
5. Wait for the database to be created (takes ~1 minute)
6. Once created, scroll down to the **"Connections"** section
7. **Copy the "Internal Database URL"** - you'll need this in the next step

> [!IMPORTANT]
> The Internal Database URL looks like:
> `postgresql://user:password@hostname/database`
> 
> Keep this URL safe - you'll use it as the `DATABASE_URL` environment variable.

## Step 3: Create Web Service on Render

1. In your Render Dashboard, click **"New +"** and select **"Web Service"**
2. Connect your GitHub repository:
   - Click **"Connect account"** if you haven't connected GitHub yet
   - Select your repository: `ImaniMarianists-StudAdmin` (or your repo name)
   - Click **"Connect"**

3. Configure the web service:
   - **Name**: `student-administration` (or any name you prefer)
   - **Region**: Same region as your database
   - **Branch**: `main` (or your default branch)
   - **Root Directory**: Leave blank
   - **Runtime**: **Python 3**
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn StudentAdministration.wsgi:application`
   - **Plan**: **Free**

4. Click **"Advanced"** to add environment variables

## Step 4: Configure Environment Variables

In the **Environment Variables** section, add the following:

| Key | Value | Notes |
|-----|-------|-------|
| `SECRET_KEY` | Generate a new secret key | See below for generation |
| `DEBUG` | `False` | Important for production |
| `ALLOWED_HOSTS` | Your Render URL | e.g., `student-administration.onrender.com` |
| `DATABASE_URL` | Your PostgreSQL Internal URL | From Step 2 |

### Generate a New SECRET_KEY

Run this Python command locally to generate a secure secret key:

```python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the output and use it as your `SECRET_KEY` value.

### Example Environment Variables

```
SECRET_KEY=django-insecure-abc123xyz789...
DEBUG=False
ALLOWED_HOSTS=student-administration.onrender.com
DATABASE_URL=postgresql://user:password@hostname/database
```

> [!WARNING]
> After deployment, you'll get your actual Render URL. You may need to update the `ALLOWED_HOSTS` environment variable with the correct URL if it differs.

## Step 5: Deploy

1. Click **"Create Web Service"**
2. Render will automatically:
   - Clone your repository
   - Install dependencies from `requirements.txt`
   - Run `build.sh` (collect static files and run migrations)
   - Start your application with gunicorn

3. Monitor the deployment logs in real-time
4. Wait for the deployment to complete (first deployment takes 5-10 minutes)

## Step 6: Verify Deployment

1. Once deployed, you'll see **"Your service is live 🎉"**
2. Click on the URL (e.g., `https://student-administration.onrender.com`)
3. Your application should load successfully!

## Step 7: Create Superuser (Admin Access)

To access the Django admin panel, you need to create a superuser:

1. In your Render Dashboard, go to your web service
2. Click on the **"Shell"** tab
3. Run the following command:

```bash
python manage.py createsuperuser
```

4. Follow the prompts to create your admin account
5. Access the admin panel at: `https://your-app.onrender.com/admin`

## Important Notes

### Free Tier Limitations

- **Automatic Sleep**: Free services sleep after 15 minutes of inactivity
- **Cold Start**: First request after sleep takes 30-60 seconds to wake up
- **Database**: Free PostgreSQL has 90-day expiration (you'll need to migrate data)
- **No Custom Domain**: Free tier uses `*.onrender.com` subdomain

### Updating Your Application

When you push changes to GitHub:

1. Render automatically detects the push
2. Triggers a new deployment
3. Rebuilds and redeploys your application

You can also manually trigger deployments from the Render Dashboard.

### Troubleshooting

#### Build Fails

- Check the build logs in Render Dashboard
- Ensure `requirements.txt` has all dependencies
- Verify `build.sh` has execute permissions

#### Application Crashes

- Check the application logs in Render Dashboard
- Verify all environment variables are set correctly
- Ensure `DATABASE_URL` is the Internal Database URL

#### Static Files Not Loading

- Verify `whitenoise` is installed
- Check that `collectstatic` ran successfully in build logs
- Ensure `STATIC_ROOT` is configured in `settings.py`

#### Database Connection Errors

- Verify `DATABASE_URL` is correct
- Use the **Internal Database URL**, not External
- Ensure database and web service are in the same region

## Environment Variables Reference

Create a `.env` file locally for development (DO NOT commit this file):

```env
SECRET_KEY=your-local-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
# DATABASE_URL is not set locally, so it uses MySQL
```

## Monitoring Your Application

- **Logs**: View real-time logs in Render Dashboard → Your Service → Logs
- **Metrics**: Monitor CPU, memory usage in the Metrics tab
- **Events**: Track deployments and restarts in the Events tab

## Next Steps

1. Set up a custom domain (requires paid plan)
2. Configure email backend for password resets
3. Set up monitoring and alerts
4. Consider upgrading to paid tier for better performance

---

## Support

- **Render Documentation**: [https://render.com/docs](https://render.com/docs)
- **Django Deployment**: [https://docs.djangoproject.com/en/stable/howto/deployment/](https://docs.djangoproject.com/en/stable/howto/deployment/)

---

**Your Start Command**: `gunicorn StudentAdministration.wsgi:application`
