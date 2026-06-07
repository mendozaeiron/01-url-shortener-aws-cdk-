"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.UrlShortenerStack = void 0;
const cdk = __importStar(require("aws-cdk-lib"));
const lambda = __importStar(require("aws-cdk-lib/aws-lambda"));
const lambdaPython = __importStar(require("@aws-cdk/aws-lambda-python-alpha"));
const apigateway = __importStar(require("aws-cdk-lib/aws-apigateway"));
const dynamodb = __importStar(require("aws-cdk-lib/aws-dynamodb"));
const path = __importStar(require("path"));
class UrlShortenerStack extends cdk.Stack {
    constructor(scope, id, props) {
        super(scope, id, props);
        // 1. Tabla DynamoDB
        const table = new dynamodb.Table(this, 'UrlTable', {
            partitionKey: { name: 'short_code', type: dynamodb.AttributeType.STRING },
            billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
            removalPolicy: cdk.RemovalPolicy.DESTROY,
        });
        // 2. Función Lambda - RUTA CORREGIDA
        const urlLambda = new lambdaPython.PythonFunction(this, 'UrlLambda', {
            entry: path.join(__dirname, '..', '..', 'backend'), // Ruta corregida
            runtime: lambda.Runtime.PYTHON_3_12,
            handler: 'main.handler',
            index: 'main.py',
            environment: {
                TABLE_NAME: table.tableName,
                BASE_URL: 'https://short.ly',
            },
            timeout: cdk.Duration.seconds(30),
            memorySize: 256,
        });
        // Permisos
        table.grantReadWriteData(urlLambda);
        // 3. API Gateway
        const api = new apigateway.LambdaRestApi(this, 'UrlApi', {
            handler: urlLambda,
            proxy: true,
            deployOptions: {
                stageName: 'prod',
            }
        });
        // 4. Outputs
        new cdk.CfnOutput(this, 'ApiUrl', {
            value: api.url,
            description: 'URL de tu API'
        });
        new cdk.CfnOutput(this, 'TableName', {
            value: table.tableName,
            description: 'Nombre de la tabla DynamoDB'
        });
    }
}
exports.UrlShortenerStack = UrlShortenerStack;
