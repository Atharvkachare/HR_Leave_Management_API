import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import LeaveRequest
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

@csrf_exempt
def leave_list_create(request):
    if request.method == 'GET':
        # Convert QuerySet to list for JsonResponse
        leaves = list(LeaveRequest.objects.all().values())
        return JsonResponse(leaves, safe=False)

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            # Use get_object_or_404 or try/except to avoid 500 if user ID is wrong
            user = User.objects.get(id=data['employee_id'])
            
            leave = LeaveRequest.objects.create(
                employee=user,
                leave_type=data['leave_type'],
                start_date=data['start_date'],
                end_date=data['end_date'],
                reason=data['reason']
            )
            return JsonResponse({"message": "Leave request created", "id": leave.id}, status=201)
        
        except (json.JSONDecodeError, KeyError, User.DoesNotExist) as e:
            return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
def leave_detail(request, pk):
    # This automatically handles the 404 error if ID is missing
    leave = get_object_or_404(LeaveRequest, pk=pk)

    if request.method == 'GET':
        return JsonResponse({
            "id": leave.id,
            "employee": leave.employee.username,
            "status": leave.status,
            "reason": leave.reason
        })

    elif request.method == 'PATCH':
        try:
            # Check if there is a body to parse
            if not request.body:
                return JsonResponse({"error": "No data provided"}, status=400)

            data = json.loads(request.body)
            
            # Update only if 'status' is present in the JSON
            if 'status' in data:
                leave.status = data['status']
                leave.save()
                return JsonResponse({
                    "message": "Status updated successfully", 
                    "new_status": leave.status
                })
            
            return JsonResponse({"error": "Field 'status' is required"}, status=400)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        except Exception as e:
            # Catch-all to see the actual error message in Postman
            return JsonResponse({"error": str(e)}, status=500)