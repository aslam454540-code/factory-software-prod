from django.http import HttpResponse
from django.shortcuts import redirect
from django.contrib import messages
from .models import ProcessingEntry


def delete_processing_fixed(request, pk):
    try:
        processing = ProcessingEntry.objects.get(pk=pk)
        material = processing.raw_material
        consumed = float(processing.raw_quantity_consumed)

        # Restore stock
        material.current_stock = material.current_stock + consumed
        material.save()

        # Delete record
        processing.delete()

        return redirect('processing_list')
    except Exception as e:
        return HttpResponse(f"Error: {e}")