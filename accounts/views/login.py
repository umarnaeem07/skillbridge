from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers.login import LoginSerializer


class LoginView(APIView):

    def post(self, request):

        serializer = LoginSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        data = serializer.validated_data

        return Response(
            {
                "access": data["access"],
                "refresh": data["refresh"],
                "user": {
                    "id": data["user"].id,
                    "email": data["user"].email,
                    "role": data["user"].role,
                },
            },
            status=status.HTTP_200_OK,
        )