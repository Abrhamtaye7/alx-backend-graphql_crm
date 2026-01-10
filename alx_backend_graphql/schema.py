import graphene
from crm.schema import Query as CRMQuery, Mutation as CRMMutation
from graphene_django import DjangoObjectType
from graphene_django.filter import DjangoFilterConnectionField # Import from .filter
class Query(CRMQuery, graphene.ObjectType):
    pass

class Mutation(CRMMutation, graphene.ObjectType):
    pass

schema = graphene.Schema(query=Query, mutation=Mutation)