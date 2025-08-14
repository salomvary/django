from django.db import models

class Alpha(models.Model):
    pass

class Bravo(models.Model):
    alphas = models.ManyToManyField(
        Alpha,
        related_name="bravos"
    )

class Charlie(models.Model):
    pass


class CharlieBravo(models.Model):
    charlie = models.ForeignKey(
        Charlie, on_delete=models.CASCADE, related_name="charlie_bravos"
    )
    bravo = models.ForeignKey(Bravo, on_delete=models.CASCADE, related_name="charlie_bravos")

class Delta(models.Model):
    bravos = models.ManyToManyField(
        Bravo, related_name="deltas"
    )
