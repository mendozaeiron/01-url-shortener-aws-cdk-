import * as cdk from 'aws-cdk-lib';
import { UrlShortenerStack } from '../lib/infrastructure-stack';

const app = new cdk.App();
new UrlShortenerStack(app, 'UrlShortenerStack', {
  env: { 
    account: process.env.CDK_DEFAULT_ACCOUNT, 
    region: 'us-east-1' 
  },
});

app.synth();