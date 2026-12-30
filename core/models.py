from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from core.validators import (
    media_type_from_filename,
    validate_image_file,
    validate_media_file,
)


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        verbose_name = "user"
        verbose_name_plural = "users"

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    profile_picture = models.ImageField(upload_to="profiles/", blank=True, null=True)
    about_description = models.TextField(blank=True, default="")
    job_title = models.CharField(max_length=200, default="Business systems developer")
    hero_heading = models.CharField(max_length=500, default="I build the system your business runs on")
    hero_description = models.TextField(
        blank=True,
        default="I put orders, bookings and customer messages into one system, and I look after it after launch.",
    )
    resume_summary = models.TextField(blank=True, default="")
    status_text = models.CharField(max_length=100, default="Available for new projects")
    location_label = models.CharField(max_length=100, default="PK // REMOTE")
    stack_label = models.CharField(max_length=200, default="Websites, admin panels, payments, automation")
    contact_email = models.EmailField(blank=True, default="")
    whatsapp_url = models.CharField(max_length=500, blank=True, default="")
    github_url = models.CharField(max_length=500, blank=True, default="")
    linkedin_url = models.CharField(max_length=500, blank=True, default="")
    cv_file = models.FileField(upload_to="cvs/", blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "profile"
        verbose_name_plural = "profiles"

    def __str__(self):
        return f"Profile of {self.user.email}"


class TechnicalSkill(models.Model):
    order = models.PositiveIntegerField(default=0)
    skill_id = models.CharField(max_length=50)
    title = models.CharField(max_length=150)
    subtitle = models.CharField(max_length=200)
    icon = models.CharField(max_length=50, default="smart_toy")
    tags = models.JSONField(default=list, blank=True)
    details = models.TextField(blank=True, default="")
    mastery = models.PositiveSmallIntegerField(default=80)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "technical skill"
        verbose_name_plural = "technical skills"

    def __str__(self):
        return f"{self.skill_id}, {self.title}"


class Project(models.Model):
    CATEGORY_CHOICES = [
        ("AI Agents", "AI Agents"),
        ("Backend", "Backend"),
        ("Automation", "Automation"),
    ]

    order = models.PositiveIntegerField(default=0)
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=200)
    year = models.PositiveIntegerField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="AI Agents")
    short_description = models.TextField()
    full_description = models.TextField(blank=True, default="")
    image = models.ImageField(upload_to="projects/", blank=True, null=True)
    image_external_url = models.URLField(
        blank=True,
        default="",
        help_text="Cover hosted elsewhere (e.g. frontend public folder). Uploaded image wins.",
    )
    tags = models.JSONField(default=list, blank=True)
    goal = models.TextField(blank=True, default="")
    result = models.TextField(blank=True, default="")
    architecture = models.JSONField(default=list, blank=True)
    pipeline_steps = models.JSONField(default=list, blank=True)
    metrics = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "-year", "id"]
        verbose_name = "project"
        verbose_name_plural = "projects"

    def __str__(self):
        return self.title


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="projects/")
    order = models.PositiveIntegerField(default=0)
    alt_text = models.CharField(max_length=200, blank=True, default="")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "project image"
        verbose_name_plural = "project images"

    def __str__(self):
        return f"{self.project.title} image #{self.order}"


class EducationItem(models.Model):
    order = models.PositiveIntegerField(default=0)
    period = models.CharField(max_length=50)
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=200)
    specialization = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "education item"
        verbose_name_plural = "education items"

    def __str__(self):
        return f"{self.institution}, {self.degree}"


class SocialLink(models.Model):
    platform = models.CharField(max_length=50)
    url = models.CharField(max_length=500)
    label = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "social link"
        verbose_name_plural = "social links"

    def __str__(self):
        return f"{self.platform}: {self.label}"


class HeroMetric(models.Model):
    order = models.PositiveIntegerField(default=0)
    value = models.CharField(max_length=50)
    label = models.CharField(max_length=100)
    color = models.CharField(max_length=20, blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "hero metric"
        verbose_name_plural = "hero metrics"

    def __str__(self):
        return f"{self.value}, {self.label}"


class Service(models.Model):
    order = models.PositiveIntegerField(default=0)
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=200)
    tagline = models.CharField(max_length=300)
    description = models.TextField(
        help_text="Long description. Line breaks are preserved; HTML is stored as-is.",
    )
    costing_you = models.TextField(
        blank=True,
        default="",
        help_text="What the current situation may be costing the owner. Blank hides the section.",
    )
    what_changes = models.TextField(
        blank=True,
        default="",
        help_text="What improves after this service. Blank hides the section.",
    )
    tech_stack = models.JSONField(
        default=list,
        blank=True,
        help_text='JSON list of tools, e.g. ["Django", "LangChain"].',
    )
    cta_text = models.CharField(max_length=200, default="Start a conversation")
    icon = models.CharField(max_length=50, default="smart_toy")
    cover_image = models.ImageField(
        upload_to="services/covers/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "service"
        verbose_name_plural = "services"

    def __str__(self):
        return self.title


class ServiceDeliverable(models.Model):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name="deliverables"
    )
    order = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "deliverable"
        verbose_name_plural = "deliverables"

    def __str__(self):
        return self.title


class ServiceProcessStep(models.Model):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name="process_steps"
    )
    order = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "process step"
        verbose_name_plural = "process steps"

    def __str__(self):
        return f"{self.order}. {self.title}"


class ServiceUseCase(models.Model):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name="use_cases"
    )
    order = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "use case"
        verbose_name_plural = "use cases"

    def __str__(self):
        return self.title


class ServiceFAQ(models.Model):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name="faqs"
    )
    order = models.PositiveIntegerField(default=0)
    question = models.CharField(max_length=300)
    answer = models.TextField()

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class ServiceMedia(models.Model):
    MEDIA_TYPE_CHOICES = [
        ("image", "Image"),
        ("video", "Video"),
    ]

    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name="media"
    )
    media_type = models.CharField(
        max_length=10, choices=MEDIA_TYPE_CHOICES, default="image"
    )
    file = models.FileField(
        upload_to="services/gallery/",
        validators=[validate_media_file],
    )
    external_url = models.URLField(
        blank=True,
        default="",
        help_text="Optional hosted URL that overrides the uploaded file, used for voiced explainer videos served from the frontend.",
    )
    poster = models.ImageField(
        upload_to="services/posters/",
        blank=True,
        null=True,
        validators=[validate_image_file],
        help_text="Thumbnail / poster frame for videos.",
    )
    caption = models.CharField(max_length=300, blank=True, default="")
    alt_text = models.CharField(max_length=200, blank=True, default="")
    order = models.PositiveIntegerField(default=0)
    featured = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "service media"
        verbose_name_plural = "service media"

    def __str__(self):
        return f"{self.service.title} {self.media_type} #{self.order}"

    def clean(self):
        super().clean()
        if self.file:
            validate_media_file(self.file)
            self.media_type = media_type_from_filename(self.file.name)
        if self.poster:
            validate_image_file(self.poster)

    def save(self, *args, **kwargs):
        if self.file and not self.media_type:
            self.media_type = media_type_from_filename(self.file.name)
        super().save(*args, **kwargs)


class BlogPost(models.Model):
    slug = models.SlugField(max_length=160, unique=True)
    title = models.CharField(max_length=200)
    excerpt = models.CharField(max_length=300)
    content = models.TextField(
        help_text="Article body in Markdown. Headings, lists and links are rendered by the frontend.",
    )
    cover_image = models.ImageField(
        upload_to="blog/covers/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    cover_alt = models.CharField(max_length=200, blank=True, default="")
    cover_external_url = models.URLField(
        blank=True,
        default="",
        help_text="Cover hosted elsewhere (e.g. frontend public folder). Uploaded cover wins.",
    )
    meta_title = models.CharField(max_length=200, blank=True, default="")
    meta_description = models.CharField(max_length=300, blank=True, default="")
    category = models.CharField(max_length=100, blank=True, default="")
    tags = models.JSONField(
        default=list,
        blank=True,
        help_text='JSON list of tags, e.g. ["website cost", "small business"].',
    )
    related_service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="blog_posts",
    )
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at", "-id"]
        verbose_name = "blog post"
        verbose_name_plural = "blog posts"

    def __str__(self):
        return self.title


class BlogPostFAQ(models.Model):
    post = models.ForeignKey(
        BlogPost, on_delete=models.CASCADE, related_name="faqs"
    )
    order = models.PositiveIntegerField(default=0)
    question = models.CharField(max_length=300)
    answer = models.TextField()

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "blog FAQ"
        verbose_name_plural = "blog FAQs"

    def __str__(self):
        return self.question


class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True, default="")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "contact message"
        verbose_name_plural = "contact messages"

    def __str__(self):
        return f"Message from {self.name} ({self.email})"


def normalize_phone(value: str) -> str:
    """Digits only, used for duplicate checks and WAHA chat ids."""
    return "".join(ch for ch in str(value or "") if ch.isdigit())


class LeadImportBatch(models.Model):
    """One CSV/Excel import: file, date and counts for date filtering."""

    filename = models.CharField(max_length=500, blank=True, default="")
    campaign = models.CharField(max_length=200, blank=True, default="")
    total_rows = models.PositiveIntegerField(default=0)
    created_count = models.PositiveIntegerField(default=0)
    duplicates_skipped = models.PositiveIntegerField(default=0)
    invalid_rows = models.PositiveIntegerField(default=0)
    imported_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-imported_at", "-id"]
        verbose_name = "Lead import batch"
        verbose_name_plural = "Lead import batches"

    def __str__(self):
        return f"{self.filename or 'Import'} ({self.imported_at:%Y-%m-%d})"


class Lead(models.Model):
    """WhatsApp client-hunting lead (business with a public number)."""

    class Status(models.TextChoices):
        NEW = "new", "New"
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"
        REPLIED = "replied", "Replied"
        INTERESTED = "interested", "Interested"
        WON = "won", "Won"
        LOST = "lost", "Lost"
        OPTED_OUT = "opted_out", "Opted out"

    class Priority(models.TextChoices):
        HIGH = "high", "High"
        MEDIUM = "medium", "Medium"
        LOW = "low", "Low"

    class ServiceNeeded(models.TextChoices):
        WHATSAPP_AUTOMATION = "whatsapp_automation", "WhatsApp automation"
        WEBSITE = "website", "Website"
        ONLINE_STORE = "online_store", "Online store"
        BOOKING = "booking", "Booking system"
        SOCIAL_MEDIA = "social_media", "Social media"
        CRM_FOLLOW_UP = "crm_follow_up", "CRM / follow-up"
        CUSTOM_SOFTWARE = "custom_software", "Custom software"
        TAX_ACCOUNTANCY = "tax_accountancy", "Tax / accountancy team"
        OTHER = "other", "Other"

    class PayPotential(models.TextChoices):
        HIGH = "high", "High"
        MEDIUM = "medium", "Medium"
        LOW = "low", "Low"
        UNKNOWN = "unknown", "Unknown"

    class PreferredChannel(models.TextChoices):
        WHATSAPP = "whatsapp", "WhatsApp"
        EMAIL = "email", "Email"
        BOTH = "both", "Both"

    business_name = models.CharField(max_length=300)
    country = models.CharField(max_length=120, blank=True, default="")
    city = models.CharField(max_length=120, blank=True, default="")
    niche = models.CharField(max_length=200, blank=True, default="")
    website = models.CharField(max_length=500, blank=True, default="")
    phone_whatsapp = models.CharField(max_length=40, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    rating = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True
    )
    reviews = models.PositiveIntegerField(null=True, blank=True)
    problem = models.TextField(blank=True, default="")
    service_angle = models.TextField(blank=True, default="")
    first_message = models.TextField(blank=True, default="")
    priority = models.CharField(
        max_length=10, choices=Priority.choices, default=Priority.MEDIUM
    )
    source_url = models.CharField(max_length=1000, blank=True, default="")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NEW, db_index=True
    )
    notes = models.TextField(blank=True, default="")
    campaign = models.CharField(max_length=200, blank=True, default="", db_index=True)
    # Categorization: one primary service plus extra tags.
    service_needed = models.CharField(
        max_length=30, choices=ServiceNeeded.choices,
        default=ServiceNeeded.WHATSAPP_AUTOMATION, db_index=True,
    )
    service_tags = models.JSONField(default=list, blank=True)
    pay_potential = models.CharField(
        max_length=10, choices=PayPotential.choices,
        default=PayPotential.UNKNOWN, db_index=True,
    )
    pay_potential_reason = models.TextField(blank=True, default="")
    language = models.CharField(max_length=60, blank=True, default="")
    preferred_channel = models.CharField(
        max_length=10, choices=PreferredChannel.choices,
        default=PreferredChannel.WHATSAPP,
    )
    # Follow-up sequence (day 2 / 5 / 10 after first send), editable per lead.
    followup_day2_message = models.TextField(blank=True, default="")
    followup_day5_message = models.TextField(blank=True, default="")
    followup_day10_message = models.TextField(blank=True, default="")
    followup_step = models.PositiveSmallIntegerField(default=0)  # follow-ups already sent
    sent_at = models.DateTimeField(null=True, blank=True)
    last_reply_at = models.DateTimeField(null=True, blank=True)
    last_reply_message = models.TextField(blank=True, default="")
    # Only messages sent by this system start the follow-up sequence.
    system_sent_at = models.DateTimeField(null=True, blank=True)
    last_outbound_message = models.TextField(blank=True, default="")
    last_error = models.TextField(blank=True, default="")
    # Normalized copies for the duplicate check (phone digits + business name).
    phone_normalized = models.CharField(max_length=40, blank=True, default="", editable=False)
    business_normalized = models.CharField(max_length=300, blank=True, default="", editable=False)
    import_batch = models.ForeignKey(
        LeadImportBatch, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="leads",
    )
    imported_at = models.DateTimeField(null=True, blank=True, db_index=True)
    # Existing leads predate import tracking: their import date is the
    # created date, labelled as estimated in the admin.
    imported_at_is_estimated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "WhatsApp lead"
        verbose_name_plural = "WhatsApp leads"
        constraints = [
            models.UniqueConstraint(
                fields=["phone_normalized", "business_normalized"],
                condition=~models.Q(phone_normalized=""),
                name="unique_lead_phone_business",
            )
        ]
        indexes = [
            models.Index(fields=["status", "campaign"]),
            models.Index(fields=["country", "niche"]),
        ]

    def save(self, *args, **kwargs):
        self.phone_normalized = normalize_phone(self.phone_whatsapp)
        self.business_normalized = " ".join(
            str(self.business_name or "").strip().lower().split()
        )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.business_name} ({self.phone_whatsapp or 'no phone'})"


class LeadSendLog(models.Model):
    """Audit log for every send attempt (WAHA or manual mark-sent)."""

    class Result(models.TextChoices):
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Skipped"
        MANUAL_SENT = "manual_sent", "Marked sent manually"

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="send_logs")
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="lead_send_logs"
    )
    channel = models.CharField(max_length=20, default="waha")
    result = models.CharField(max_length=20, choices=Result.choices)
    detail = models.TextField(blank=True, default="")
    message_preview = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "lead send log"
        verbose_name_plural = "lead send logs"

    def __str__(self):
        return f"{self.lead_id} {self.result} {self.created_at:%Y-%m-%d %H:%M}"


class LeadSettings(models.Model):
    """Singleton settings for WhatsApp lead sending."""

    daily_limit = models.PositiveIntegerField(default=20)
    min_delay_seconds = models.PositiveIntegerField(default=45)
    max_delay_seconds = models.PositiveIntegerField(default=120)
    waha_base_url = models.CharField(max_length=500, blank=True, default="")
    waha_session = models.CharField(max_length=120, blank=True, default="")
    waha_api_key_encrypted = models.TextField(blank=True, default="")
    # Generated by the backend, never pasted by the admin. WAHA receives
    # it only inside the session webhook config; dashboard sees masked state.
    webhook_secret_encrypted = models.TextField(blank=True, default="")
    webhook_configured_at = models.DateTimeField(null=True, blank=True)
    webhook_last_event_at = models.DateTimeField(null=True, blank=True)
    webhook_last_event_type = models.CharField(max_length=80, blank=True, default="")
    webhook_last_error = models.TextField(blank=True, default="")
    webhook_last_rejected_at = models.DateTimeField(null=True, blank=True)
    webhook_last_rejected_reason = models.CharField(max_length=300, blank=True, default="")
    ai_provider = models.CharField(max_length=40, blank=True, default="openai")
    ai_model = models.CharField(max_length=160, blank=True, default="")
    ai_base_url = models.CharField(max_length=500, blank=True, default="")
    ai_api_key_encrypted = models.TextField(blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "lead sending settings"
        verbose_name_plural = "lead sending settings"

    def set_waha_api_key(self, value):
        from core.secret_crypto import encrypt_secret
        self.waha_api_key_encrypted = encrypt_secret(value.strip()) if value.strip() else ""

    def get_waha_api_key(self):
        from core.secret_crypto import decrypt_secret
        return decrypt_secret(self.waha_api_key_encrypted)

    def get_webhook_secret(self):
        from core.secret_crypto import decrypt_secret
        return decrypt_secret(self.webhook_secret_encrypted)

    def set_ai_api_key(self, value):
        from core.secret_crypto import encrypt_secret
        self.ai_api_key_encrypted = encrypt_secret(value.strip()) if value.strip() else ""

    def get_ai_api_key(self):
        from core.secret_crypto import decrypt_secret
        return decrypt_secret(self.ai_api_key_encrypted)

    def ensure_webhook_secret(self):
        """Create the HMAC secret once and store only ciphertext."""
        secret = self.get_webhook_secret()
        if secret:
            return secret
        import secrets
        from core.secret_crypto import encrypt_secret
        secret = secrets.token_urlsafe(48)
        self.webhook_secret_encrypted = encrypt_secret(secret)
        self.save(update_fields=["webhook_secret_encrypted", "updated_at"])
        return secret

    def rotate_webhook_secret(self):
        import secrets
        from core.secret_crypto import encrypt_secret
        secret = secrets.token_urlsafe(48)
        self.webhook_secret_encrypted = encrypt_secret(secret)
        self.save(update_fields=["webhook_secret_encrypted", "updated_at"])
        return secret

    @classmethod
    def load(cls) -> "LeadSettings":
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return f"Daily limit {self.daily_limit}, delay {self.min_delay_seconds}-{self.max_delay_seconds}s"


class LeadBulkSendJob(models.Model):
    """Server-side bulk send job; a background thread walks lead_ids with
    human delays and checks the pause/stop flag between sends."""

    class JobStatus(models.TextChoices):
        RUNNING = "running", "Running"
        PAUSED = "paused", "Paused"
        STOPPED = "stopped", "Stopped"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    status = models.CharField(
        max_length=20, choices=JobStatus.choices, default=JobStatus.RUNNING
    )
    lead_ids = models.JSONField(default=list)
    ai_message_ids = models.JSONField(default=list, blank=True)
    current_index = models.PositiveIntegerField(default=0)
    sent_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    skipped_count = models.PositiveIntegerField(default=0)
    daily_limit = models.PositiveIntegerField(default=20)
    min_delay_seconds = models.PositiveIntegerField(default=45)
    max_delay_seconds = models.PositiveIntegerField(default=120)
    last_error = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="lead_bulk_jobs"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "lead bulk send job"
        verbose_name_plural = "lead bulk send jobs"

    def __str__(self):
        return f"Bulk job {self.pk} {self.status} {self.current_index}/{len(self.lead_ids or [])}"


class LeadReplyDraft(models.Model):
    """Human-approved reply draft. Drafts are never auto-sent: an admin
    must approve first, then explicitly send."""

    class Kind(models.TextChoices):
        REPLY = "reply", "Reply"
        OBJECTION_PRICE = "objection_price", "Objection: price"
        OBJECTION_TRUST = "objection_trust", "Objection: trust"
        OBJECTION_TIMING = "objection_timing", "Objection: timing"
        QUALIFY = "qualify", "Qualify (budget / need)"

    class DraftStatus(models.TextChoices):
        PENDING = "pending", "Pending approval"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        SENT = "sent", "Sent"

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="reply_drafts")
    kind = models.CharField(max_length=30, choices=Kind.choices, default=Kind.REPLY)
    incoming_message = models.TextField(blank=True, default="")
    draft_text = models.TextField()
    language = models.CharField(max_length=60, blank=True, default="")
    tone = models.CharField(max_length=60, blank=True, default="friendly")
    suggested_status = models.CharField(max_length=20, blank=True, default="")
    status = models.CharField(
        max_length=20, choices=DraftStatus.choices, default=DraftStatus.PENDING, db_index=True
    )
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="lead_reply_drafts"
    )
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="lead_draft_reviews"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "lead reply draft"
        verbose_name_plural = "lead reply drafts"

    def __str__(self):
        return f"Draft {self.pk} for lead {self.lead_id} ({self.status})"


class LeadWebhookEvent(models.Model):
    """One verified WAHA webhook delivery, kept for audit and idempotency."""

    event_id = models.CharField(max_length=160, blank=True, default="", db_index=True)
    event_type = models.CharField(max_length=80, db_index=True)
    session = models.CharField(max_length=120, blank=True, default="")
    lead = models.ForeignKey(
        Lead, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="webhook_events",
    )
    phone_normalized = models.CharField(max_length=40, blank=True, default="", db_index=True)
    message_id = models.CharField(max_length=300, blank=True, default="", db_index=True)
    body = models.TextField(blank=True, default="")
    ack = models.CharField(max_length=40, blank=True, default="")
    payload = models.JSONField(default=dict, blank=True)
    processed = models.BooleanField(default=True)
    detail = models.TextField(blank=True, default="")
    # Replies inbox: null means the admin has not read this incoming reply yet.
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "lead webhook event"
        verbose_name_plural = "lead webhook events"
        constraints = [
            models.UniqueConstraint(
                fields=["event_id"],
                condition=~models.Q(event_id=""),
                name="unique_lead_webhook_event_id",
            )
        ]
        indexes = [models.Index(fields=["event_type", "created_at"])]

    def __str__(self):
        return f"{self.event_type} {self.phone_normalized} {self.created_at:%Y-%m-%d %H:%M}"


class LeadAIMessage(models.Model):
    """AI-written outbound message in the human approval queue.

    Prompt and output are both kept for audit. Source is honest: ai when a
    provider answered, fallback when the template writer was used.
    """

    class Kind(models.TextChoices):
        FIRST = "first", "First message"
        FOLLOWUP_DAY2 = "followup_day2", "Follow-up day 2"
        FOLLOWUP_DAY5 = "followup_day5", "Follow-up day 5"
        FOLLOWUP_DAY10 = "followup_day10", "Follow-up day 10"
        REPLY = "reply", "Reply"

    class Source(models.TextChoices):
        AI = "ai", "AI provider"
        FALLBACK = "fallback", "Template fallback"

    class QueueStatus(models.TextChoices):
        PENDING = "pending", "Pending approval"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="ai_messages")
    kind = models.CharField(max_length=30, choices=Kind.choices, default=Kind.FIRST, db_index=True)
    provider = models.CharField(max_length=60, blank=True, default="")
    model = models.CharField(max_length=160, blank=True, default="")
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.FALLBACK)
    prompt = models.TextField(blank=True, default="")
    output = models.TextField()
    status = models.CharField(max_length=20, choices=QueueStatus.choices, default=QueueStatus.PENDING, db_index=True)
    error = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="lead_ai_messages")
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="lead_ai_approvals")
    approved_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "lead AI message"
        verbose_name_plural = "lead AI messages"

    def __str__(self):
        return f"AI {self.kind} for lead {self.lead_id} ({self.status}, {self.source})"
