from django.db import models


class Task(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=500, null=False, blank=True)
    contents = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = verbose_name_plural = "タスク"

    def __str__(self):
        return f"{self.id} {self.name} {self.contents[:50]}"
