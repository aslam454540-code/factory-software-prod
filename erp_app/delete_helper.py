from django.shortcuts import redirect
from django.contrib import messages
from .models import ProcessingEntry


def delete_processing_record(request, pk):
    try:
        processing = ProcessingEntry.objects.get(pk=pk)
        material = processing.raw_material
        consumed = processing.raw_quantity_consumed

        # Restore stock (ADD BACK what was consumed)
        material.current_stock += consumed
        material.save()

        # Delete the record
        processing.delete()

        messages.success(request, f'Processing deleted! {consumed} {material.unit} returned to stock.')
    except Exception as e:
        messages.error(request, f'Error: {e}')

    return redirect('processing_list')