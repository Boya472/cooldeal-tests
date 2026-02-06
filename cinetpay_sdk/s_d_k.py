class Cinetpay:
    def __init__(self, *args, **kwargs):
        pass

    def create_payment(self, *args, **kwargs):
        # renvoie un faux résultat pour que le projet fonctionne
        return {
            "code": "201",
            "message": "PAYMENT_CREATED",
            "data": {}
        }

    def verify_payment(self, *args, **kwargs):
        # renvoie un faux résultat
        return {
            "code": "00",
            "message": "PAYMENT_SUCCESS"
        }
