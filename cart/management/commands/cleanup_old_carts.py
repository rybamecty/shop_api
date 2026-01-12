from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from cart.models import Cart


class Command(BaseCommand):
    help = 'Очистка неактивных корзин старше заданного количества дней'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Количество дней неактивности (по умолчанию 30)'
        )

    def handle(self, *args, **options):
        days = options['days']
        cutoff_date = timezone.now() - timedelta(days=days)

        # Находим старые неактивные корзины
        old_carts = Cart.objects.filter(updated_at__lt=cutoff_date)
        count = old_carts.count()

        if count == 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Нет корзин старше {days} дней'
                )
            )
            return

        # Удаляем старые корзины
        old_carts.delete()

        self.stdout.write(
            self.style.SUCCESS(
                f'Успешно удалено {count} неактивных корзин старше {days} дней'
            )
        )
