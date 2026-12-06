from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from locations.models import District, Area
from complaints.models import ComplaintCategory, SubCategory
from inventory.models import EquipmentItem

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the KSEB CMS database with initial demo data (districts, areas, categories, sample users)."

    def handle(self, *args, **options):
        self.stdout.write("Seeding districts & areas...")
        districts_areas = {
            'Kollam': ['Kollam Town Section', 'Karunagappally Section', 'Punalur Section'],
            'Thiruvananthapuram': ['Vellayambalam Section', 'Attingal Section'],
            'Ernakulam': ['Kochi Central Section', 'Aluva Section'],
            'Kozhikode': ['Kozhikode Town Section', 'Vadakara Section'],
        }
        for i, (dist_name, areas) in enumerate(districts_areas.items()):
            district, _ = District.objects.get_or_create(name=dist_name)
            for j, area_name in enumerate(areas):
                Area.objects.get_or_create(
                    district=district, name=area_name,
                    defaults={'section_code': f"KSEB-{dist_name[:3].upper()}-{i}{j}"}
                )

        self.stdout.write("Seeding complaint categories...")
        categories = [
            ('Power Failure', 'bi-lightning-charge', 'high'),
            ('Street Light Problem', 'bi-lamp', 'medium'),
            ('Meter Problem', 'bi-speedometer', 'medium'),
            ('Billing Issue', 'bi-receipt', 'low'),
            ('Transformer Issue', 'bi-diagram-3', 'critical'),
            ('Low Voltage', 'bi-graph-down', 'medium'),
            ('Electrical Line Damage', 'bi-exclamation-diamond', 'critical'),
            ('Household Electricity', 'bi-house-door', 'medium'),
        ]
        for name, icon, priority in categories:
            ComplaintCategory.objects.get_or_create(
                name=name, defaults={'icon': icon, 'default_priority': priority}
            )

        self.stdout.write("Seeding sub-categories...")
        subcategories = {
            'Billing Issue': [
                'High Bill', 'Incorrect Bill', 'Previous Bill Pending', 'Meter Reading Issue',
                'Bill Not Received', 'Payment Not Updated', 'Tariff Related Issue',
            ],
            'Electrical Line Damage': [
                'Broken Electric Pole', 'Damaged Electrical Wire', 'Fallen Wire', 'Loose Wire',
                'Spark from Line', 'Tree Touching Electrical Line', 'Damaged Service Line',
            ],
            'Household Electricity': [
                'New Electricity Connection', 'Connection Delay', 'Disconnection Issue',
                'Reconnection Request', 'Service Connection Problem', 'Name Change',
                'Load Change', 'Shifting of Connection',
            ],
            'Low Voltage': [
                'Low Voltage at Home', 'Frequent Voltage Fluctuation', 'Voltage Drop',
                'Single Phase Problem', 'Three Phase Problem', 'Voltage Surge',
            ],
            'Meter Problem': [
                'Meter Not Working', 'Meter Display Error', 'Meter Reading Error', 'Meter Damaged',
                'Meter Replacement', 'Meter Sealed/Damaged', 'Meter Sparking', 'Smart Meter Problem',
            ],
            'Power Failure': [
                'Complete Power Failure', 'Frequent Power Cut', 'Power Failure in Area',
                'Power Fluctuation', 'Unexpected Power Cut', 'Power Restoration Delay',
            ],
            'Street Light Problem': [
                'Street Light Not Working', 'Light Flickering', 'Broken Street Light',
                'Damaged Pole', 'Light Always ON', 'New Street Light Request',
                'Street Light Wiring Problem',
            ],
            'Transformer Issue': [
                'Transformer Failure', 'Transformer Overheating', 'Transformer Sparking',
                'Transformer Oil Leakage', 'Transformer Noise', 'Transformer Damage',
                'Transformer Overload', 'Transformer Replacement',
            ],
        }
        for category_name, sub_names in subcategories.items():
            category = ComplaintCategory.objects.filter(name=category_name).first()
            if not category:
                continue
            for sub_name in sub_names:
                SubCategory.objects.get_or_create(category=category, name=sub_name)

        first_area = Area.objects.first()

        self.stdout.write("Creating demo staff accounts (if not present)...")
        demo_users = [
            ('admin1', 'Admin', 'One', User.Role.ADMIN, False),
            ('officer1', 'Officer', 'Kumar', User.Role.OFFICER, True),
            ('tech1', 'Tech', 'Nair', User.Role.TECHNICIAN, True),
            ('citizen1', 'Citizen', 'Menon', User.Role.CITIZEN, True),
        ]
        for username, first, last, role, needs_area in demo_users:
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username, password='kseb@12345', first_name=first, last_name=last,
                    email=f"{username}@example.com", role=role, phone_number='9999999999',
                )
                if needs_area:
                    user.area = first_area
                if role == User.Role.ADMIN:
                    user.is_staff = True
                    user.is_superuser = True
                user.save()
                self.stdout.write(self.style.SUCCESS(f"  Created {role}: {username} / kseb@12345"))

        self.stdout.write("Seeding equipment items...")
        equipment_items = [
            ("Electrical Fuse", "EQ001", "pcs", 100, 20),
            ("PVC Insulation Tape", "EQ002", "rolls", 50, 10),
            ("Service Wire", "EQ003", "meters", 500, 100),
            ("LED Street Light", "EQ004", "pcs", 30, 5),
            ("MCB", "EQ005", "pcs", 40, 10),
            ("Distribution Box", "EQ006", "pcs", 25, 5),
            ("Insulator", "EQ007", "pcs", 80, 15),
            ("Electrical Cable", "EQ008", "meters", 1000, 200),
            ("Lightning Arrester", "EQ009", "pcs", 20, 5),
            ("Fuse Carrier", "EQ010", "pcs", 60, 10),
            ("Cable Joint Kit", "EQ011", "pcs", 35, 8),
            ("Earthing Rod", "EQ013", "pcs", 40, 10),
            ("Street Light Bracket", "EQ015", "pcs", 30, 5),
        ]
        for name, code, unit, qty, threshold in equipment_items:
            EquipmentItem.objects.update_or_create(
                code=code,
                defaults={
                    'name': name,
                    'unit': unit,
                    'quantity_in_stock': qty,
                    'minimum_threshold': threshold
                }
            )

        self.stdout.write(self.style.SUCCESS("Seeding complete!"))
