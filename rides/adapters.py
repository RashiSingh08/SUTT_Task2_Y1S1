from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect


class BitsOnlyAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        data = sociallogin.account.extra_data
        email = (sociallogin.user.email or "").lower()
        if not email.endswith("@" + settings.ALLOWED_EMAIL_DOMAIN):
            messages.error(request, "Use your BITS email to sign in.")
            raise ImmediateHttpResponse(redirect("account_login"))
