from django.shortcuts import render
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage 
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q 

from fibonacci.models import Product, Review
from fibonacci.serializers import ProductSerializer, ReviewSerializer

@api_view(['GET'])
def getProducts(request):
    query = request.query_params.get('keyword')
    if query == None:
        query = ''
    
    products = Product.objects.filter(
        Q(name__icontains=query) | 
        Q(user__first_name__icontains=query)
    ).order_by('-_id')
    
    page = request.query_params.get('page')
    if page is None or page.strip() == '':
        page = 1 
    else: 
        try:
            page = int(page)
        except ValueError: 
            page = 1 

    paginator = Paginator(products, 8)

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage: 
        products = paginator.page(paginator.num_pages)

   
    serializer = ProductSerializer(products, many=True, context={'request': request}) 
    return Response({'products': serializer.data, 'page': page, 'pages': paginator.num_pages}) 


@api_view(['GET'])
def getTopProducts(request): 
    products = Product.objects.filter(rating__gte=4).order_by('-rating')[:5]
    
    serializer = ProductSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
def getProduct(request, pk):
    try:
        product = Product.objects.get(_id=pk)
       
        serializer = ProductSerializer(product, many=False, context={'request': request})
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'detail': 'Produto não encontrado'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def createProductReview(request, pk):
    user = request.user 
    product = Product.objects.get(_id=pk)
    data = request.data

    alreadyExists = product.review_set.filter(user=user).exists()

    if alreadyExists: 
        content = {'Atenção': 'Produto já revisado'} 
        return Response(content, status=status.HTTP_400_BAD_REQUEST)

    elif int(data['rating']) == 0:
        content = {'Atenção': 'Por favor selecione uma nota/categoria'}
        return Response(content, status=status.HTTP_400_BAD_REQUEST)

    else:
        review = Review.objects.create(
            user=user,
            product=product,
            name=user.first_name if user.first_name else user.email, 
            rating=data['rating'],
            comment=data['comment']
        )
        
        reviews = product.review_set.all()
        product.numReviews = len(reviews)

        total = 0 
        for i in reviews: 
            total += i.rating
            
        product.rating = total / len(reviews)
        product.save()
        
        return Response({'detail': 'Revisão Adicionada'}, status=status.HTTP_201_CREATED)