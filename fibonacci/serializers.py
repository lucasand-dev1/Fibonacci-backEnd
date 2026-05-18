from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from .models import Product, Order, OrderItem, Review, ShippingAddress, Category, ProductImage, Comment, ArtistProfile
 
 
# ─────────────────────────────────────────────
#  USUÁRIO
# ─────────────────────────────────────────────
class UserSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField(read_only=True)
    _id = serializers.SerializerMethodField(read_only=True)
    isAdmin = serializers.SerializerMethodField(read_only=True)
 
    class Meta:
        model = User
        fields = ['id', '_id', 'username', 'email', 'name', 'isAdmin']
 
    def get__id(self, obj):
        return obj.id
 
    def get_isAdmin(self, obj):
        return obj.is_staff
 
    def get_name(self, obj):
        name = obj.first_name
        if name == "":
            name = obj.email
        return name
 
 
class UserSerializerWithToken(UserSerializer):
    token = serializers.SerializerMethodField(read_only=True)
 
    class Meta:
        model = User
        fields = ['id', '_id', 'username', 'email', 'name', 'isAdmin', 'token']
 
    def get_token(self, obj):
        token = RefreshToken.for_user(obj)
        return str(token.access_token)
 
 
# ─────────────────────────────────────────────
#  AVALIAÇÃO
# ─────────────────────────────────────────────
class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'
 
 
# ─────────────────────────────────────────────
#  COMENTÁRIO
# ─────────────────────────────────────────────
class CommentSerializer(serializers.ModelSerializer):
    username = serializers.SerializerMethodField(read_only=True)
 
    class Meta:
        model = Comment
        fields = ['id', 'product', 'user', 'username', 'email', 'content', 'created']
 
    def get_username(self, obj):
        if obj.user:
            return obj.user.username
        return "Usuário Anônimo"
 
 
# ─────────────────────────────────────────────
#  PRODUTO
# ─────────────────────────────────────────────
class ProductSerializer(serializers.ModelSerializer):
    # ✅ CORRIGIDO: apenas um campo 'image', usando SerializerMethodField
    #    para montar a URL absoluta com o domínio do backend
    id = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField()
    brand = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
 
    class Meta:
        model = Product
        # ✅ CORRIGIDO: apenas um 'fields', sem duplicata
        fields = ['id', 'name', 'price', 'image', 'brand', 'category', 'category_name', 'description', 'rating', 'numReviews', 'countInstock']
 
    def get_id(self, obj):
        return obj._id
 
    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image:
            image_url = obj.image.url
            # ✅ Monta URL absoluta: http://127.0.0.1:8000/media/images/foto.jpg
            if request is not None:
                return request.build_absolute_uri(image_url)
            return image_url
        return None
 
    def get_price(self, obj):
        if obj.price is not None:
            return str(obj.price)
        return "0.00"
 
    def get_brand(self, obj):
        if obj.brand:
            return obj.brand
        return "Artista Independente"
 
    def get_category_name(self, obj):
        if obj.category:
            return obj.category.name
        return None
 
 
# ─────────────────────────────────────────────
#  ENDEREÇO DE ENTREGA
# ─────────────────────────────────────────────
class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = '__all__'
 
 
# ─────────────────────────────────────────────
#  ITEM DO PEDIDO
# ─────────────────────────────────────────────
class OrderItemSerializer(serializers.ModelSerializer):
    product_details = serializers.SerializerMethodField(read_only=True)
 
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_details', 'order', 'name', 'qty', 'price', 'image']
 
    def get_product_details(self, obj):
        if obj.product:
            return {"name": obj.product.name, "price": str(obj.product.price)}
        return None
 
 
# ─────────────────────────────────────────────
#  PEDIDO
# ─────────────────────────────────────────────
class OrderSerializer(serializers.ModelSerializer):
    orderItems = serializers.SerializerMethodField(read_only=True)
    shippingAddress = serializers.SerializerMethodField(read_only=True)
    user_details = serializers.SerializerMethodField(read_only=True)
 
    class Meta:
        model = Order
        fields = '__all__'
 
    def get_orderItems(self, obj):
        items = obj.orderitem_set.all()
        return OrderItemSerializer(items, many=True).data
 
    def get_shippingAddress(self, obj):
        try:
            address = obj.shippingaddress
            return ShippingAddressSerializer(address, many=False).data
        except Exception:
            return None
 
    def get_user_details(self, obj):
        if obj.user:
            return UserSerializer(obj.user, many=False).data
        return None
 
 
# ─────────────────────────────────────────────
#  PERFIL DE ARTISTA
# ─────────────────────────────────────────────
class ArtistProfileSerializer(serializers.ModelSerializer):
    # ✅ CORRIGIDO: URLs absolutas para as imagens do artista
    profile_image = serializers.SerializerMethodField()
    banner_image = serializers.SerializerMethodField()
 
    class Meta:
        model = ArtistProfile
        fields = [
            'is_artist', 'location', 'bio',
            'profile_image', 'banner_image',
            'instagram', 'facebook', 'twitter'
        ]
 
    def get_profile_image(self, obj):
        request = self.context.get('request')
        if obj.profile_image:
            if request is not None:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None
 
    def get_banner_image(self, obj):
        request = self.context.get('request')
        if obj.banner_image:
            if request is not None:
                return request.build_absolute_uri(obj.banner_image.url)
            return obj.banner_image.url
        return None
 
 
# ─────────────────────────────────────────────
#  LISTA DE ARTISTAS
# ─────────────────────────────────────────────
class ArtistListSerializer(serializers.ModelSerializer):
    profile = serializers.SerializerMethodField(read_only=True)
 
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'profile']
 
    def get_profile(self, obj):
        try:
            profile = obj.artist_profile
            # ✅ Passa o request para o serializer filho, para montar URLs absolutas
            return ArtistProfileSerializer(profile, context=self.context).data
        except Exception:
            return None
 