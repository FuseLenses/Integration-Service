# Integration Service

A Django-based multi-channel e-commerce integration service that syncs products, variants, prices, and inventory between MySQL and Shopify, eBay, and Amazon.

## Features

- **Multi-Channel Sync**: Sync products to Shopify, eBay, and Amazon
- **Mapping Engine**: Flexible rule-based data transformation
- **Flow Tracking**: End-to-end visibility of sync operations
- **Webhook Support**: Real-time updates from marketplaces
- **Modern APIs**: RESTful API with comprehensive filtering
- **Docker Support**: Easy deployment with Docker Compose

## Quick Start

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd integration_service
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Run migrations and create demo data**
   ```bash
   docker-compose exec web python manage.py migrate
   docker-compose exec web python scripts/demo_data.py
   ```

5. **Access the application**
   - API: http://localhost:8001/api/
   - Admin: http://localhost:8001/admin/

### Manual Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create demo data**
   ```bash
   python scripts/demo_data.py
   ```

5. **Start the development server**
   ```bash
   python manage.py runserver 8001
   ```

## API Documentation

The API provides endpoints for:

- **Flows**: Monitor and replay integration flows
- **Products**: Product management and sync operations
- **Mappings**: Rule management and testing
- **Logs**: Integration log viewing
- **Webhooks**: Webhook event management

### Key Endpoints

```
GET    /api/flows/                    # List flow runs
POST   /api/flows/{id}/replay/        # Replay a flow
GET    /api/products/                 # List products
POST   /api/products/{id}/sync/       # Sync product
POST   /api/mappings/test/            # Test mapping rules
GET    /api/logs/                     # View integration logs
```

### Authentication

All API endpoints require token authentication:

```
Authorization: Token your-api-token-here
```

## Configuration

### Environment Variables

Key configuration options in `.env`:

```bash
# Database
DB_NAME=integration_service
DB_USER=integration_user
DB_PASSWORD=your_password

# Channel APIs
SHOPIFY_SHOP_NAME=your-shop
SHOPIFY_ACCESS_TOKEN=your-token
EBAY_APP_ID=your-app-id
AMAZON_REFRESH_TOKEN=your-token

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0
```

### Channel Setup

#### Shopify
- Create a private app in your Shopify admin
- Get the access token and shop name
- Configure webhooks for real-time updates

#### eBay
- Register as an eBay developer
- Create an application to get API credentials
- Set up OAuth tokens for authentication

#### Amazon
- Register for Amazon Selling Partner API
- Create IAM user with appropriate permissions
- Get refresh tokens and marketplace IDs

## Architecture

### Core Components

- **Catalog App**: Product, variant, and inventory models
- **Flows App**: Flow tracking and orchestration
- **Mappings App**: Rule-based data transformation
- **Channels App**: Platform-specific integrations
- **API App**: RESTful API endpoints

### Data Flow

1. **Source**: MySQL database with existing product data
2. **Mapping**: Rules transform data for each channel
3. **Sync**: Channel services push data to marketplaces
4. **Tracking**: Flow runs and logs provide visibility
5. **Webhooks**: Real-time updates from marketplaces

## Development

### Project Structure

```
integration_service/
├── core/                  # Django settings and configuration
├── apps/
│   ├── catalog/          # Product models and DTOs
│   ├── flows/            # Flow tracking and orchestration
│   ├── mappings/         # Mapping engine and rules
│   ├── channels/         # Platform integrations
│   ├── api/              # REST API endpoints
│   └── reconciliation/   # Data reconciliation
├── scripts/              # Management scripts
├── docker-compose.yml    # Docker configuration
└── requirements.txt      # Python dependencies
```

### Adding New Channels

1. Create channel service in `apps/channels/`
2. Add DTOs in `apps/catalog/channel_dtos.py`
3. Create mapping rules for the channel
4. Add webhook handlers in `apps/api/webhooks.py`

### Testing

```bash
# Run tests
python manage.py test

# Test specific app
python manage.py test apps.mappings

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## Deployment

### Production Considerations

- Use PostgreSQL instead of MySQL for better performance
- Set up Redis for Celery task queue
- Configure proper logging and monitoring
- Set up SSL certificates for webhooks
- Use environment-specific settings

### Monitoring

- Monitor flow run success rates
- Track API response times
- Set up alerts for failed syncs
- Monitor webhook processing

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

[Your License Here]

## Support

For support and questions:
- Create an issue in the repository
- Check the API documentation
- Review the mapping examples
