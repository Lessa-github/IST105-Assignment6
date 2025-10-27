from django.shortcuts import render, redirect
from .forms import DataInputForm
from .models import CalculationEntry
import json

def input_view(request):
    if request.method == 'POST':
        form = DataInputForm(request.POST)
        if form.is_valid():
            a = form.cleaned_data['a']
            b = form.cleaned_data['b']
            c = form.cleaned_data['c']
            d = form.cleaned_data['d']
            e = form.cleaned_data['e']
            
            original_values = [a, b, c, d, e]
            results = {}
            warnings = []
            
            if any(val < 0 for val in original_values):
                warnings.append("Warning: One or more input values are negative.")
            
            try:
                average = sum(original_values) / len(original_values)
            except ZeroDivisionError:
                average = 0
            
            results['average'] = average
            results['is_average_greater_50'] = average > 50
            
            positive_values = [val for val in original_values if val > 0]
            positive_count = len(positive_values)
            results['positive_count'] = positive_count
            results['is_positive_count_even'] = (positive_count & 1) == 0
            
            list_gt_10 = sorted([val for val in original_values if val > 10])
            results['sorted_list_gt_10'] = list_gt_10
            sorted_list_gt_10_as_string = ', '.join(map(str, list_gt_10)) if list_gt_10 else "None"
            
            try:
                entry = CalculationEntry(
                    input_a=a, input_b=b, input_c=c, input_d=d, input_e=e,
                    average=results['average'],
                    is_average_greater_50=results['is_average_greater_50'],
                    positive_count=results['positive_count'],
                    is_positive_count_even=results['is_positive_count_even'],
                    sorted_list_gt_10_str=sorted_list_gt_10_as_string
                )
                entry.save()
                results['save_status'] = "Data saved to MongoDB successfully."
            except Exception as mongo_error:
                results['save_status'] = f"Error saving to MongoDB: {mongo_error}"
                
            context = {
                'form': form,
                'original_values': original_values,
                'results': results,
                'warnings': warnings
            }
            return render(request, 'bitwise/results.html', context)
        else:
            context = {'form': form, 'error': "Invalid input. Please ensure all values are numeric."}
            return render(request, 'bitwise/input_form.html', context)
    
    form = DataInputForm()
    return render(request, 'bitwise/input_form.html', {'form': form})

def list_entries_view(request):
    try:
        entries = CalculationEntry.objects.all().order_by('-timestamp')
        context = {'entries': entries}
    except Exception as mongo_error:
        error = f"Error fetching data from MongoDB: {mongo_error}"
        context = {'error': error}
    return render(request, 'bitwise/all_entries.html', context)
