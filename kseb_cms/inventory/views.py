from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404

from .forms import EquipmentItemForm, StockTransactionForm
from .models import EquipmentItem, StockTransaction


def is_admin(user):
    return user.is_authenticated and user.is_admin_role


@user_passes_test(is_admin, login_url='accounts:login')
def inventory_list(request):
    items = EquipmentItem.objects.all()
    low_stock_count = sum(1 for i in items if i.is_low_stock)
    return render(request, 'inventory/list.html', {'items': items, 'low_stock_count': low_stock_count})


@user_passes_test(is_admin, login_url='accounts:login')
def add_item(request):
    if request.method == 'POST':
        form = EquipmentItemForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Equipment item added to inventory.")
            return redirect('inventory:list')
    else:
        form = EquipmentItemForm()
    return render(request, 'inventory/item_form.html', {'form': form, 'title': 'Add Equipment Item'})


@user_passes_test(is_admin, login_url='accounts:login')
def edit_item(request, pk):
    item = get_object_or_404(EquipmentItem, pk=pk)
    if request.method == 'POST':
        form = EquipmentItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Equipment item updated successfully.")
            return redirect('inventory:list')
    else:
        form = EquipmentItemForm(instance=item)
    return render(request, 'inventory/item_form.html', {'form': form, 'title': 'Edit Equipment Item', 'item': item})


@user_passes_test(is_admin, login_url='accounts:login')
def delete_item(request, pk):
    item = get_object_or_404(EquipmentItem, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, "Equipment item deleted successfully.")
        return redirect('inventory:list')
    return render(request, 'inventory/item_confirm_delete.html', {'item': item})


@user_passes_test(is_admin, login_url='accounts:login')
def record_transaction(request):
    if request.method == 'POST':
        form = StockTransactionForm(request.POST)
        if form.is_valid():
            txn = form.save(commit=False)
            txn.recorded_by = request.user
            txn.save()
            messages.success(request, "Stock transaction recorded.")
            return redirect('inventory:list')
    else:
        form = StockTransactionForm()
    return render(request, 'inventory/record_transaction.html', {'form': form})


@user_passes_test(is_admin, login_url='accounts:login')
def transaction_history(request):
    transactions = StockTransaction.objects.select_related('item', 'technician', 'complaint')
    return render(request, 'inventory/history.html', {'transactions': transactions})
