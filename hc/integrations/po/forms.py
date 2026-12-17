from __future__ import annotations

from django import forms


class PushoverForm(forms.Form):
    error_css_class = "has-error"
    prio = forms.IntegerField(initial=0, min_value=-3, max_value=2)
    prio_up = forms.IntegerField(initial=0, min_value=-3, max_value=2)

    def get_value(self, key: str) -> str:
        prio = self.cleaned_data["prio"]
        prio_up = self.cleaned_data["prio_up"]
        return f"{key}|{prio}|{prio_up}"
