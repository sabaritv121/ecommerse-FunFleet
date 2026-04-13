import os

filepath = r"c:\Users\SABARINATH TV\.gemini\antigravity\scratch\ecom\ecom_app\views.py"

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

target = """        order = Order.objects.create(
            first_name=request.POST.get('first_name', ''),
            last_name=request.POST.get('last_name', ''),
            email=request.POST.get('email', ''),
            address=request.POST.get('address', ''),
            city=request.POST.get('city', ''),
        )"""

replacement = """        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        
        user = None
        if phone:
            from .models import UserProfile
            from django.contrib.auth.models import User
            
            profile = UserProfile.objects.filter(phone_number=phone).first()
            if profile:
                user = profile.user
            else:
                user = User.objects.create(username=phone, first_name=first_name, last_name=last_name, email=email)
                UserProfile.objects.create(user=user, phone_number=phone)

        order = Order.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            address=request.POST.get('address', ''),
            city=request.POST.get('city', ''),
        )"""

content = content.replace(target, replacement)
content = content.replace(target.replace('\n', '\r\n'), replacement.replace('\n', '\r\n'))

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated successfully")
