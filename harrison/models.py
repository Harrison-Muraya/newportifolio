import uuid

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class GalleryImage(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='gallery/')
    category = models.CharField(max_length=50, choices=[
        ('projects', 'Projects'),
        ('workspace', 'Workspace'),
        ('team', 'Team & Events'),
    ], default='projects')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gallery_images')

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title

    def like_count(self):
        return self.likes.count()

    def comment_count(self):
        return self.comments.count()


class ImageLike(models.Model):
    image = models.ForeignKey(GalleryImage, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('image', 'user')

    def __str__(self):
        return f"{self.user.username} likes {self.image.title}"


class ImageComment(models.Model):
    image = models.ForeignKey(GalleryImage, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.text[:50]}"


class ContactMessage(models.Model):
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_messages')
    email = models.EmailField(blank=True, null=True)
    name = models.CharField(max_length=100, blank=True)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f"Message from {self.display_name} at {self.sent_at.strftime('%Y-%m-%d %H:%M')}"

    @property
    def display_name(self):
        if self.sender:
            return self.sender.get_full_name() or self.sender.username
        return self.name or 'Anonymous'

    @property
    def display_email(self):
        if self.sender:
            return self.sender.email
        return self.email or 'No email provided'


class Project(models.Model):
    """Represents a featured project card with optional background image"""
    COLORS = [
        ('violet', 'Violet'),
        ('blue', 'Blue'),
        ('emerald', 'Emerald'),
        ('rose', 'Rose'),
        ('yellow', 'Yellow'),
        ('pink', 'Pink'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    tags = models.CharField(max_length=500, help_text='Comma-separated tags e.g. Laravel,Livewire,Tailwind')
    url = models.URLField(blank=True)
    url_label = models.CharField(max_length=50, default='View Project')
    color = models.CharField(max_length=20, choices=COLORS, default='violet')
    bg_image = models.ImageField(upload_to='project_bgs/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title

    def get_tags_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]


class DarajaTransaction(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_SUCCESS = 'success'
    STATUS_FAILED = 'failed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_ERROR = 'error'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_SUCCESS, 'Success'),
        (STATUS_FAILED, 'Failed'),
        (STATUS_CANCELLED, 'Cancelled'),
        (STATUS_ERROR, 'Error'),
    ]

    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    merchant_request_id = models.CharField(max_length=100, blank=True)
    checkout_request_id = models.CharField(max_length=100, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    phone_masked = models.CharField(max_length=32)
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    response_code = models.CharField(max_length=20, blank=True)
    response_description = models.CharField(max_length=255, blank=True)
    customer_message = models.CharField(max_length=255, blank=True)
    result_code = models.CharField(max_length=20, blank=True)
    result_description = models.CharField(max_length=255, blank=True)
    mpesa_receipt = models.CharField(max_length=100, blank=True)
    callback_received_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.phone_masked} - KES {self.amount} - {self.status}"
