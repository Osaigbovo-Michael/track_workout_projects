from rest_framework.permissions import IsAuthenticated

class IsOwnerOfResourceOrReadonly(IsAuthenticated):
    """
    Custom permission to only allow owners of an object to edit it.
    Assumes the model instance has an `user` attribute.
    """
    
    def has_object_permission(self, request, view, obj):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        
        return obj.user == request.user