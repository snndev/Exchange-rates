from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import requests

@csrf_exempt
def home(request):
    if request.method == "POST":
        try:
            from_currency = request.POST.get("from")
            to_currency = request.POST.get("to")
            amount = float(request.POST.get("amount", 0))

            if not from_currency or not to_currency:
                return JsonResponse({"error": "Valyutalarni tanlang."}, status=400)

            rates_data = get_exchange_rates()
            if not rates_data:
                return JsonResponse({"error": "Kurslarni yuklab bo'lmadi"}, status=500)

            exchange_rates = rates_data['rates']

            # Valyutalar kurslarini olamiz
            from_rate = exchange_rates.get(from_currency)
            to_rate = exchange_rates.get(to_currency)

            if from_rate is None or to_rate is None:
                return JsonResponse({"error": "Valyutalardan biri topilmadi."}, status=400)

            result = amount * to_rate / from_rate
            return JsonResponse({
                "result": round(result, 2),
                "rate": round(to_rate / from_rate, 6),
                "from_amount": amount,
                "from_currency": from_currency,
                "to_currency": to_currency
            })

        except ValueError:
            return JsonResponse({"error": "Miqdor noto'g'ri formatda."}, status=400)
        except Exception as e:
            return JsonResponse({"error": f"Xatolik: {str(e)}"}, status=500)

    return render(request, 'home.html')

def get_rates(request):
    try:
        rates_data = get_exchange_rates()
        if not rates_data:
            return JsonResponse({"error": "Kurslarni yuklab bo'lmadi"}, status=500)
        return JsonResponse(rates_data)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def get_exchange_rates():
    try:
        response = requests.get("https://open.er-api.com/v6/latest/USD")
        data = response.json()

        if data.get('result') != 'success':
            return None

        return {
            'rates': data['rates'],
            'last_updated': data.get('time_last_update_utc')
        }
    except Exception as e:
        print(f"Kurslarni olishda xatolik: {str(e)}")
        return None
