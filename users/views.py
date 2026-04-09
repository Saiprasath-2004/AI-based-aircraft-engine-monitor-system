from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views import View
from django.contrib.auth.decorators import login_required 
from django.contrib.auth import logout as auth_logout
import numpy as np
import joblib
from .forms import RegisterForm, LoginForm, UpdateUserForm, UpdateProfileForm
from . models import UserPredictModel
from .forms import UserPredictDataForm



# import serial

# ser = serial.Serial()
# ser.port = 'COM6'
# ser.baudrate = 9600
# ser.bytesize = 8
# ser.parity = serial.PARITY_NONE
# ser.stopbits = serial.STOPBITS_ONE

# import time
# import re

# def serialget():
#     value=[]
#     ser.open()
#     time.sleep(1)
#     v=b'A'
#     ser.write(v)
#     while True:
#         for line in ser.read():
#             if chr(line) != '#':
#                 value.append(chr(line))
#             else:
#                 print("end")
#                 ser.close()
#                 return value


# def request(request):
#     str1=''
#     val=[]
#     va=serialget()
#     print(va)
#     for v in va:
#         if(v=='*'):
#             continue
#         else:  
#             if(v!='$'): 
#                 str1+=v
#             else:
#                 print(str1)
#                 cleaned_str = re.sub(r'[^0-9.,]', '', str1)
#                 try:
#                     val = [float(num) for num in cleaned_str.split(',')]
#                 except ValueError:
#                     print(f"Error converting {cleaned_str} to float.")
#                 str1=""
               
#     return render(request, 'app/model.html', {'val1':int(val[0])})












import firebase_admin
from firebase_admin import credentials, db
from django.http import JsonResponse



cred = credentials.Certificate("users/aerohealth-3dee5-firebase-adminsdk-fbsvc-5156de77eb.json")


if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://aerohealth-3dee5-default-rtdb.firebaseio.com/'
    })


from django.http import JsonResponse


def fetch_firebase_data(request):
    ref1 = db.reference('/AircraftEngine/RPM')
    ref2 = db.reference('/AircraftEngine/Temperature')
    ref3 = db.reference('/AircraftEngine/Torque')
    ref4 = db.reference('/AircraftEngine/Voltage')
    # ref5 = db.reference('/Monitoring/pota')
    # ref6 = db.reference('/Monitoring/temp')
    

    data = ref1.get()
    data2 = ref2.get()
    data3 = ref3.get()
    data4 = ref4.get()
    # data5 = ref5.get()
    # data6 = ref6.get()
    

    if data or data2 or data3 or data4:
        print('Data from /AircraftEngine/RPM:', data)
        try:
            data = int(data)  
        except ValueError:
            return JsonResponse({'error': 'Data in /AircraftEngine/hum is not a valid integer'}, status=400)
    if data or data2 or data3 or data4:
        return render(request, 'app/model.html', {'data': data,'data2': data2,'data3': data3,'data4':data4})
        



import firebase_admin
from firebase_admin import credentials,db

def initialize_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate("users/aerohealth-3dee5-firebase-adminsdk-fbsvc-5156de77eb.json")
        firebase_admin.initialize_app(cred, {
            'databaseURL': 'https://aerohealth-3dee5-default-rtdb.firebaseio.com/'  # Replace with your database URL
        })

initialize_firebase()
ref = db.reference('AircraftEngine')









    

















def home(request):
    return render(request, 'users/home.html')

@login_required(login_url='users-register')


def index(request):
    return render(request, 'app/index.html')

class RegisterView(View):
    form_class = RegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def dispatch(self, request, *args, **kwargs):
        # will redirect to the home page if a user tries to access the register page while logged in
        if request.user.is_authenticated:
            return redirect(to='/')

        # else process dispatch as it otherwise normally would
        return super(RegisterView, self).dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            form.save()

            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')

            return redirect(to='login')

        return render(request, self.template_name, {'form': form})


# Class based view that extends from the built in login view to add a remember me functionality

class CustomLoginView(LoginView):
    form_class = LoginForm

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')

        if not remember_me:
            # set session expiry to 0 seconds. So it will automatically close the session after the browser is closed.
            self.request.session.set_expiry(0)

            # Set session as modified to force data updates/cookie to be saved.
            self.request.session.modified = True

        # else browser session will be as long as the session cookie time "SESSION_COOKIE_AGE" defined in settings.py
        return super(CustomLoginView, self).form_valid(form)


class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject'
    success_message = "We've emailed you instructions for setting your password, " \
                      "if an account exists with the email you entered. You should receive them shortly." \
                      " If you don't receive an email, " \
                      "please make sure you've entered the address you registered with, and check your spam folder."
    success_url = reverse_lazy('users-home')


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_message = "Successfully Changed Your Password"
    success_url = reverse_lazy('users-home')


@login_required
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect(to='users-profile')
    else:
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=request.user.profile)

    return render(request, 'users/profile.html', {'user_form': user_form, 'profile_form': profile_form})


Model = joblib.load('users/Best_Model.pkl')

def model(request):

    if request.method == 'POST':

        fields = ['Air_temperature','Process_temperature','Rotational_speed','Torque','Tool_wear']

        form = UserPredictDataForm(request.POST)

        features = []
        for i in fields:
            info = float(request.POST[i])
            features.append(info)

        Final_features = np.array([features])

        prediction = Model.predict(Final_features)
        actual_output = int(prediction[0])

        print(actual_output)

        failure_types = {
            0: 'Heat Dissipation Failure',
            1: 'No Failure',
            2: 'Overstrain Failure',
            3: 'Power Failure',
            4: 'Random Failures',
            5: 'Tool Wear Failure'
        }

        actual_output1 = failure_types.get(actual_output)

        # Firebase
        initialize_firebase()
        ref = db.reference('AircraftEngine')

        ref.update({
            'Result': actual_output1,
            'FailureType': actual_output1
        })

        print("Output:", actual_output)

        # Save form data
        if form.is_valid():
            print('Saving data in Form')
            form_instance = form.save()
            form_instance.save()

        data = UserPredictModel.objects.latest('id')
        data.Label = actual_output
        data.save()

        return render(request, 'app/result.html',
                      {'form': form, 'prediction_text': actual_output1})

    else:
        print('Else working')
        form = UserPredictDataForm()

    return render(request, 'app/model.html', {'form': form})

from .models import Profile
def profile_database(request):

    data=Profile.objects.all()
    
    return render(request,'app/profile_list.html',{'database':data})




 
