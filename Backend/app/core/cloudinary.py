"""
Cloudinary configuration — initialises the cloudinary SDK using settings from .env.
Cloud name is extracted from the CLOUDINARY_URL or set directly via CLOUDINARY_CLOUD_NAME.
"""
import cloudinary

from app.core.config import settings

cloudinary.config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret,
    secure=True,
)