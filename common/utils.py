from django.core.exceptions import ObjectDoesNotExist
from rest_framework.exceptions import NotFound


def get_object_or_404_message(model_class, object_id, field_name='id'):
    try:
        return model_class.objects.get(pk=object_id)
    except ObjectDoesNotExist as exc:
        raise NotFound({field_name: f"{model_class.__name__} with id={object_id} does not exist."}) from exc
