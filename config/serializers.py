from rest_framework import serializers
from .models import *

from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth import login
from .models import Kullanici,Rol
from django.contrib.auth.hashers import make_password

from django.contrib.auth.hashers import check_password
from django.db import connection
from django.contrib.auth.decorators import login_required

from .models import Urunler,Arac,YardimUlasimDetay,Depo,ToplanmaAlanlari,YardimUlasim,KullaniciYakinView,ViewAlanYetkilileri,SevkiyattaYukler,Ihtiyac,DepoYetkilisiView,VwTamamlananYardimUlasimlari,TamamlananIhtiyaclar
import re
from django.db import transaction
from datetime import date
import requests
from django.shortcuts import render
from math import radians, cos, sin, asin, sqrt
from django.http import JsonResponse
import math

class IhtiyacSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ihtiyac
        fields = '__all__'

class DepoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Depo
        fields = '__all__'

class AracSerializer(serializers.ModelSerializer):
    class Meta:
        model = Arac
        fields = '__all__'



class AlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToplanmaAlanlari
        fields = '__all__'

class UrunSerializer(serializers.ModelSerializer):
    class Meta:
        model = Urunler
        fields = '__all__'
class KullaniciSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kullanici
        fields = '__all__'
from rest_framework import serializers
from django.contrib.auth.models import User

class LoginSerializer(serializers.Serializer):
    tc = serializers.CharField(max_length=11)
    sifre = serializers.CharField(write_only=True)