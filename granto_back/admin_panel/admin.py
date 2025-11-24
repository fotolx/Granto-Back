from django.contrib import admin
from adminsortable2.admin import SortableStackedInline, SortableAdminBase, CustomInlineFormSet
from .utils import admin_register
from .models import *

class UsersAdmin(admin.ModelAdmin):
    pass
class ChoiceAdmin(admin.ModelAdmin):
    fsm_field = ['state',]
    pass
class AnswerAdmin(admin.ModelAdmin):
    pass
class PollQuestionAdmin(admin.ModelAdmin):
    pass
class SubmissionAdmin(admin.ModelAdmin):
    pass
class ChoiceInline(admin.StackedInline):
    extra = 0
    model = Choice
    fk_name = 'question' #,'next_question']
    pass
class QuestionInline(admin.StackedInline):
    extra = 0
    model = Question
    inlines = (ChoiceInline,)
    pass
class QuestionAdmin(admin.ModelAdmin):
    inlines = (ChoiceInline,)
    ordering = ('id',)
    pass

class VisibleOrderingCustomInlineFormSet(CustomInlineFormSet):
    """
    This is almost the same as the CustomInlineFormSet from django-admin-sortable2, but this version makes the order field visible and disabled.
    The reason to create this custom formset is django-admin-sortable2 makes the order field hidden by default without providing any settings to change that behavior.
    """
    def __init__(self, default_order_direction=None, default_order_field=None, **kwargs):
        self.default_order_direction = default_order_direction
        self.default_order_field = default_order_field
        if default_order_field:
            if default_order_field in self.form.base_fields:
                order_field = self.form.base_fields[default_order_field]
            else:
                order_field = self.model._meta.get_field(default_order_field).formfield()
                self.form.base_fields[default_order_field] = order_field
                self.form.declared_fields[default_order_field] = order_field

            # ---------- CUSTOM PART START ----------
            # order_field.is_hidden = True  # this line is commented out to make the field visible
            order_field.required = False  # this line is untouched
            # order_field.widget = widgets.HiddenInput(attrs={'class': '_reorder_'})  # this line is commented out to make the field visible
            order_field.widget.attrs['class'] = '_reorder_'  # _reorder_ class is necessary as it's set in the above line but it's added here without HiddenInput
            # ---------- CUSTOM PART END ----------

        super().__init__(**kwargs)

class VisibleOrderingSortableStackedInline(SortableStackedInline):
    """
    This is almost the same as the default SortableTabularInline, but it uses a custom formset to make the order field visible.
    The reason to create this custom inline is django-admin-sortable2 makes the order field hidden by default without providing any settings to change that behavior.
    """
    formset = VisibleOrderingCustomInlineFormSet

class PollQuestionInline(VisibleOrderingSortableStackedInline):
    extra = 0
    model = PollQuestion
    inlines = (QuestionInline,)
    fields = ("question",)
    pass
class PollAdmin(SortableAdminBase, admin.ModelAdmin):
    inlines = (PollQuestionInline,)
    pass

class SequencePollInline(admin.StackedInline):
    extra = 0
    model = SequencePoll
    pass
class SequencePollAdmin(admin.ModelAdmin):
    pass
class SequenceAdmin(admin.ModelAdmin):
    inlines = (SequencePollInline,)
    pass

class CheckPrevAnswerAdmin(admin.ModelAdmin):
    extra = 0
    model = CheckPrevAnswer
    pass

admin_register(namespace=globals())