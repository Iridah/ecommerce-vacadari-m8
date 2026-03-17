from django import forms
from django.utils.text import slugify
from .models import Producto, Categoria


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'categoria', 'descripcion', 'precio', 'stock', 'imagen', 'disponible']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del producto',
            }),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción opcional',
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Precio en CLP (sin decimales)',
                'min': '1',
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Unidades disponibles',
                'min': '0',
            }),
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'disponible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'nombre': 'Nombre del producto',
            'categoria': 'Categoría',
            'descripcion': 'Descripción',
            'precio': 'Precio (CLP)',
            'stock': 'Stock disponible',
            'imagen': 'Imagen del producto',
            'disponible': 'Visible en catálogo',
        }

    def clean_precio(self):
        precio = self.cleaned_data.get('precio')
        if precio is not None and precio <= 0:
            raise forms.ValidationError('El precio debe ser mayor a $0.')
        return precio

    def clean_stock(self):
        stock = self.cleaned_data.get('stock')
        if stock is not None and stock < 0:
            raise forms.ValidationError('El stock no puede ser negativo.')
        return stock

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre', '').strip()
        if not nombre:
            raise forms.ValidationError('El nombre no puede estar vacío.')
        return nombre

    def save(self, commit=True):
        producto = super().save(commit=False)
        # Generar slug único automáticamente
        base_slug = slugify(producto.nombre)
        slug = base_slug
        n = 1
        from .models import Producto as P
        qs = P.objects.filter(slug=slug)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        while qs.exists():
            slug = f'{base_slug}-{n}'
            n += 1
            qs = P.objects.filter(slug=slug)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
        producto.slug = slug
        if commit:
            producto.save()
        return producto


class ActualizarCantidadForm(forms.Form):
    cantidad = forms.IntegerField(
        min_value=0,
        max_value=999,
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-sm text-center',
            'style': 'width: 75px;',
        }),
        error_messages={
            'min_value': 'La cantidad no puede ser negativa.',
            'max_value': 'Cantidad demasiado alta.',
            'invalid': 'Ingresa un número válido.',
        }
    )
