from django.urls import include, path
from rest_framework_simplejwt.views import TokenRefreshView

from service_rules.tracking_views import (
    CourierLocationUpdateView,
    RastreoPedidoView,
)

from .views import (
    BranchListView,
    CustomerListView,
    SedeHorarioView,
    MeView,
    CartView,
    CartItemAddView,
    CartItemDetailView,
    OrderListCreateView,
    CustomerOrderCancelView,
    OrderStatusView,
    RegisterView,
    HealthCheckView,
    PasswordChangeView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    TeamMemberStatusView,
    TeamMemberListCreateView,
    TeamMemberAuditListView,
    CustomTokenObtainPairView,
)
from .catalog_views import (
    PublicCategoryListView,
    PublicProductListView,
    ManagedProductListView,
    ManagedProductDetailView,
    ManagedCategoryListView,
    ManagedBranchListView,
    ManagedCategoryDetailView,
    InventoryAlertListView,
)
from .inventory_views import (
    ManagedInventoryListCreateView,
    ManagedInventoryDetailView,
    ManagedInventoryDisableView,
)
from .delivery_views import (
    AssignDeliveryView,
    AcceptCourierOrderView,
    CourierOrdersView,
    NotificationListView,
    NotificationReadView,
)
from .coverage_views import (
    ValidarCoberturaView,
    ZonaCoberturaDetailView,
    ZonaCoberturaListCreateView,
)
from .kitchen_views import KitchenOrderQueueView
from .order_status_views import OrderStatusUpdateView
from .report_views import (
    CourierReportExportView,
    SalesReportExportView,
    SalesReportView,
)

urlpatterns = [
    path("", include("operations.urls")),
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="login"),
    path("auth/login", CustomTokenObtainPairView.as_view(), name="login-no-slash"),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("usuarios/", RegisterView.as_view(), name="customer-register"),
    path("auth/token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/password-change/", PasswordChangeView.as_view(), name="password-change"),
    path("auth/password-reset/", PasswordResetRequestView.as_view(), name="password-reset-request"),
    path(
        "auth/password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
    path("me/", MeView.as_view(), name="me"),
    path("customers/", CustomerListView.as_view(), name="customers"),
    path("branches/", BranchListView.as_view(), name="branches"),
    path("branches/<int:pk>/horario/", SedeHorarioView.as_view(), name="branch-schedule"),
    path("categories/", PublicCategoryListView.as_view(), name="categories"),
    path("products/", PublicProductListView.as_view(), name="products"),
    path("management/branches/", ManagedBranchListView.as_view(), name="managed-branches"),
    path("management/categories/", ManagedCategoryListView.as_view(), name="managed-categories"),
    path(
        "management/categories/<int:pk>/",
        ManagedCategoryDetailView.as_view(),
        name="managed-category",
    ),
    path("management/products/", ManagedProductListView.as_view(), name="managed-products"),
    path(
        "management/products/<int:pk>/",
        ManagedProductDetailView.as_view(),
        name="managed-product",
    ),
    path("orders/", OrderListCreateView.as_view(), name="orders"),
    path("orders/<int:pk>/cancel/", CustomerOrderCancelView.as_view(), name="order-cancel"),
    path("orders/<int:pk>/status/", OrderStatusView.as_view(), name="order-status"),
    path(
        "orders/<int:pk>/state/",
        OrderStatusUpdateView.as_view(),
        name="order-status-update",
    ),
    path(
        "kitchen/orders/",
        KitchenOrderQueueView.as_view(),
        name="kitchen-order-queue",
    ),
    # Rastreo GPS para el cliente y actualización de ubicación del repartidor.
    path("tracking/<str:token>/", RastreoPedidoView.as_view(), name="order-tracking"),
    path(
        "courier/orders/<int:pk>/location/",
        CourierLocationUpdateView.as_view(),
        name="courier-location-update",
    ),
    path("team-members/", TeamMemberListCreateView.as_view(), name="team-members"),
    path(
        "team-members/<int:pk>/status/",
        TeamMemberStatusView.as_view(),
        name="team-member-status",
    ),
    path("team-members/audit/", TeamMemberAuditListView.as_view(), name="team-member-audit"),
    path("coverage/zones/", ZonaCoberturaListCreateView.as_view(), name="coverage-zones-list-create"),
    path("coverage/zones/<int:pk>/", ZonaCoberturaDetailView.as_view(), name="coverage-zones-detail"),
    path("coverage/validate/", ValidarCoberturaView.as_view(), name="coverage-validate"),
    path("management/reports/sales/", SalesReportView.as_view(), name="sales-report"),
    path("management/reports/sales/export/", SalesReportExportView.as_view(), name="sales-report-export"),
    path("management/reports/couriers/export/", CourierReportExportView.as_view(), name="couriers-report-export"),
]