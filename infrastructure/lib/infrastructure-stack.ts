import * as cdk from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as lambdaPython from '@aws-cdk/aws-lambda-python-alpha';
import * as apigateway from 'aws-cdk-lib/aws-apigateway';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import { Construct } from 'constructs';
import * as path from 'path';

export class UrlShortenerStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    // 1. Tabla DynamoDB
    const table = new dynamodb.Table(this, 'UrlTable', {
      partitionKey: { name: 'short_code', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    // 2. Función Lambda - RUTA CORREGIDA
    // Función Lambda
const urlLambda = new lambdaPython.PythonFunction(this, 'UrlLambda', {
  entry: path.join(__dirname, '..', '..', 'backend'),
  runtime: lambda.Runtime.PYTHON_3_12,
  handler: 'handler',        // ← CAMBIA esto (solo 'handler', no 'main.handler')
  index: 'main.py',          // ← Esto está bien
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