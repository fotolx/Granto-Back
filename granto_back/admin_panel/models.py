from django.db import models, transaction
from django.contrib.auth.models import User
from django.forms import ValidationError
from django_fsm import *
# import settings
# from PIL import Image

STATES = ('New', 'Step 1', 'Step 2', 'Finished')
STATES = list(zip(STATES, STATES))

class Users(models.Model):
    username = models.OneToOneField(User, blank=True, null=True, on_delete=models.CASCADE)
    tg_id = models.BigIntegerField()
    chat_id = models.CharField(max_length=20, blank=True, null=True)
    first_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(null=True, blank=True, default=None)
    phone = models.CharField(max_length=15, null=True, blank=True, default=None)
    reg_date = models.DateField(auto_now=True)
    mail_confirmed = models.BooleanField(default=False)
    banned = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)
    # avatar = models.ImageField(default='account.png', upload_to='images/profile/')
    about = models.TextField(default='',blank=True)

    def __str__(self):
        return self.user
    
    # resizing images
    def save(self, *args, **kwargs):
        super().save()
        pass
        # img = Image.open(self.avatar.path)
        # if img.height > 100 or img.width > 100:
        #     new_img = (100, 100)
        #     img.thumbnail(new_img)
        #     img.save(self.avatar.path)

class Sequence(models.Model):
    'Порядок опросов'
    title = models.CharField(max_length=100, unique=True)
    active = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        if not self.active:
            return super(Sequence, self).save(*args, **kwargs)
        with transaction.atomic():
            Sequence.objects.filter(
                active=True).update(active=False)
            return super(Sequence, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.active) + ' - ' + self.title
    
class Poll(models.Model):
    'Опросы'
    title = models.CharField(max_length=4096)
    description = models.CharField(max_length=4096)
    visible = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.visible:
            return super(Poll, self).save(*args, **kwargs)
        with transaction.atomic():
            Poll.objects.filter(
                visible=True).update(visible=False)
            return super(Poll, self).save(*args, **kwargs)
    def __str__(self):
        return str(self.visible) + ' - ' + self.title

class SequencePoll(models.Model):
    'Порядок опросов'
    sequence = models.ForeignKey(Sequence, on_delete=models.DO_NOTHING)
    poll = models.ForeignKey(Poll, on_delete=models.DO_NOTHING)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sequence','order']  # Сортируем по полю order

    def __str__(self):
        return self.sequence.title + ' - ' + str(self.order) + ' - ' +  self.poll.title

class Question(models.Model):
    'Вопросы'
    title = models.CharField(max_length=500)
    description = models.TextField(max_length=500, blank=True, null=True, default=None)

    TYPES = [
        ('TX', 'TEXT'),
        ('CH', 'CHOICE'),
        ('MC', 'MULTIPLE_CHOICE'),
        ('RE', 'REDIRECT'),
        ('MS', 'MESSAGE'),
        ('IF', 'IF'),
    ]
    type = models.CharField(max_length = 2, 
                                choices = TYPES, 
                                default = 'CH')
    max_variants = models.PositiveIntegerField(default=1)
    visible = models.BooleanField(default=False)
    required = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    next_question = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL)
    next_poll = models.ForeignKey(Poll, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        pass
        # ordering = ['order']  # Сортируем по полю order

    def __str__(self):
           return str(self.id) + ' - ' + str(self.visible) + ' [' + self.type + '] - ' + self.title



class Choice(models.Model):
    'Варианты ответов'
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    title = models.CharField(max_length=100)
    index = models.PositiveIntegerField(null=True, blank=True)
    text = models.TextField(max_length=500, blank=True, null=True, default=None)
    next_choice = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL)
    next_question = models.ForeignKey(Question, null=True, blank=True, on_delete=models.SET_NULL, related_name='next_choices')
    next_poll = models.ForeignKey(Poll, null=True, blank=True, on_delete=models.SET_NULL)
    state = FSMField(choices=STATES, default="New", blank=True)


    def __str__(self):
        return str(self.id) + ' - ' + self.question.title+' - '+self.title


class Submission(models.Model):
    'Заполненный опрос'
    userId = models.IntegerField(db_index=True)
    poll = models.ForeignKey('Poll', on_delete=models.CASCADE)
    submitTime = models.DateTimeField(auto_now_add=True)


class Answer(models.Model):
    'Ответы'
    user = models.OneToOneField(User, on_delete=models.DO_NOTHING)
    question = models.ForeignKey(Question, on_delete=models.DO_NOTHING)
    choice = models.ForeignKey(Choice, on_delete=models.DO_NOTHING)
    answer_text = models.CharField(max_length=255,  null=True, blank=True, default=None)
    created = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        
        return self.choice.title
    

class PollQuestion(models.Model):
    'Опросы и вопросы'
    step = models.IntegerField(default=1) # TODO Delete field
    poll = models.ForeignKey(Poll, on_delete=models.DO_NOTHING)
    question = models.ForeignKey(Question, on_delete=models.DO_NOTHING)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']  # Сортируем по полю 
        pass

    def __str__(self):
        return self.poll.title+' - '+self.question.title
    
class CheckPrevAnswer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.DO_NOTHING, related_name='question_to_check')
    choice = models.ForeignKey(Choice, on_delete=models.DO_NOTHING)
    logical_operation = models.CharField(max_length=10, choices=[
        ('>', '>'), 
        ('<', '<'),
        ('=', '='),
        ('>=', '>='),
        ('<=', '<='),
        ('!=', '!='),
        ('equal', 'equal'),
        ('not_equal', 'not_equal'),
        ])
    value = models.CharField(max_length=500)
    next_question_if_yes = models.ForeignKey(Question, on_delete=models.DO_NOTHING, related_name='next_question_if_yes')
    next_question_if_no = models.ForeignKey(Question, on_delete=models.DO_NOTHING, related_name='next_question_if_no')

    def __str__(self):
        return str(self.question.id)+" - "+self.question.title+" - "+str(self.choice.id)+" - "+self.choice.title