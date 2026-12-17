from django import forms

from .models import Item, TodoList


class ListForm(forms.ModelForm):
    name = forms.CharField(
        max_length=100,
        strip=True,
        error_messages={"required": "Please enter a list name."},
        widget=forms.TextInput(attrs={"placeholder": "e.g. Groceries"}),
    )

    class Meta:
        model = TodoList
        fields = ("name",)

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if not name:
            raise forms.ValidationError("Please enter a list name.")
        return name


class ItemForm(forms.ModelForm):
    text = forms.CharField(
        max_length=500,
        strip=True,
        error_messages={"required": "Please enter an item."},
        widget=forms.TextInput(attrs={"placeholder": "Add an item and press Enter"}),
    )

    class Meta:
        model = Item
        fields = ("text",)

    def clean_text(self):
        text = (self.cleaned_data.get("text") or "").strip()
        if not text:
            raise forms.ValidationError("Please enter an item.")
        return text
