from django.db import models
from django.utils import timezone


class FlowRun(models.Model):
    PENDING = 'PENDING'
    RUNNING = 'RUNNING'
    SUCCESS = 'SUCCESS'
    WARNING = 'WARNING'
    ERROR = 'ERROR'
    RETRY = 'RETRY'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (RUNNING, 'Running'),
        (SUCCESS, 'Success'),
        (WARNING, 'Warning'),
        (ERROR, 'Error'),
        (RETRY, 'Retry'),
    ]

    entity_type = models.CharField(max_length=50)  # product, variant, price, inventory
    channel = models.CharField(max_length=50)  # shopify, ebay, amazon
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    started_at = models.DateTimeField(null=True)
    finished_at = models.DateTimeField(null=True)
    duration_ms = models.IntegerField(null=True)
    dedupe_key = models.CharField(max_length=255, unique=True)
    trigger = models.JSONField()  # {source: str, args: dict}
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'flows_flowrun'
        indexes = [
            models.Index(fields=['entity_type', 'channel', 'status']),
            models.Index(fields=['dedupe_key']),
            models.Index(fields=['created_at']),
        ]

    def start(self):
        self.status = self.RUNNING
        self.started_at = timezone.now()
        self.save()

    def complete(self, status=SUCCESS):
        self.status = status
        self.finished_at = timezone.now()
        if self.started_at:
            self.duration_ms = int((self.finished_at - self.started_at).total_seconds() * 1000)
        self.save()


class FlowStep(models.Model):
    flow_run = models.ForeignKey(FlowRun, on_delete=models.CASCADE, related_name='steps')
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=FlowRun.STATUS_CHOICES)
    attempt = models.IntegerField(default=1)
    started_at = models.DateTimeField(null=True)
    finished_at = models.DateTimeField(null=True)
    duration_ms = models.IntegerField(null=True)
    note = models.TextField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'flows_flowstep'
        indexes = [
            models.Index(fields=['flow_run', 'name']),
            models.Index(fields=['status']),
        ]


class IntegrationLog(models.Model):
    IN = 'IN'
    OUT = 'OUT'
    DIRECTION_CHOICES = [(IN, 'Inbound'), (OUT, 'Outbound')]

    flow_run = models.ForeignKey(FlowRun, on_delete=models.CASCADE, related_name='logs')
    step = models.CharField(max_length=100)
    direction = models.CharField(max_length=3, choices=DIRECTION_CHOICES)
    channel = models.CharField(max_length=50)
    endpoint = models.CharField(max_length=255)
    status = models.CharField(max_length=20)
    http_code = models.IntegerField(null=True)
    attempt = models.IntegerField(default=1)
    duration_ms = models.IntegerField()
    dedupe_key = models.CharField(max_length=255)
    message = models.TextField(null=True)
    request_json = models.JSONField(null=True)
    response_json = models.JSONField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'flows_integrationlog'
        indexes = [
            models.Index(fields=['flow_run', 'step']),
            models.Index(fields=['channel', 'endpoint']),
            models.Index(fields=['dedupe_key']),
            models.Index(fields=['created_at']),
        ]

    @classmethod
    def record(cls, flow_run, step, direction, channel, endpoint, status, **kwargs):
        return cls.objects.create(
            flow_run=flow_run,
            step=step,
            direction=direction,
            channel=channel,
            endpoint=endpoint,
            status=status,
            **kwargs
        )


class WebhookEvent(models.Model):
    channel = models.CharField(max_length=50)
    topic = models.CharField(max_length=100)
    received_at = models.DateTimeField(auto_now_add=True)
    payload = models.JSONField()
    flow_run = models.ForeignKey(FlowRun, null=True, on_delete=models.SET_NULL)
    processed = models.BooleanField(default=False)
    error = models.TextField(null=True)

    class Meta:
        db_table = 'flows_webhookevent'
        indexes = [
            models.Index(fields=['channel', 'topic']),
            models.Index(fields=['received_at']),
            models.Index(fields=['processed']),
        ]
