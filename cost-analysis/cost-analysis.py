import oci
import datetime
import os
import pandas as pd
import smtplib
import email.utils
from email.message import EmailMessage
import ssl
from io import BytesIO


def email_delivery(output):
    print("Preparing to send email with cost calculation data...")
    df = pd.DataFrame(output)
    excel_buffer = BytesIO()
    df.to_excel(excel_buffer, index=False)
    excel_buffer.seek(0)

    sender = os.environ["SMTP_SENDER"]
    sender_name = os.getenv("SMTP_SENDER_NAME", sender)
    recipient = os.environ["SMTP_RECIPIENT"]
    username = os.environ["SMTP_USERNAME"]
    password = os.environ["SMTP_PASSWORD"]
    host = os.environ["SMTP_HOST"]
    port = int(os.getenv("SMTP_PORT", "587"))
    SUBJECT = '30-day Cost Summary Report'
    BODY_TEXT = ("OCI 30-day Cost Summary Report\r\n"
                 "Please review the attached report.\r\n"
                 )
    msg = EmailMessage()
    msg['Subject'] = SUBJECT
    msg['From'] = email.utils.formataddr((sender_name, sender))
    msg['To'] = recipient
    msg.add_alternative(BODY_TEXT, subtype='text')
    msg.add_attachment(
        excel_buffer.read(),
        maintype='application',
        subtype='vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        filename='cost_calculation_output.xlsx'
    )

    with smtplib.SMTP(host, port) as server:
        server.ehlo()
        server.starttls(context=ssl.create_default_context(
            purpose=ssl.Purpose.SERVER_AUTH, cafile=None, capath=None))
        server.ehlo()
        server.login(username, password)
        server.sendmail(sender, recipient, msg.as_string())
    print("Email successfully sent!")


def cost_calculation(config):
    time_to = datetime.datetime.now().replace(
        hour=0, minute=0, second=0, microsecond=0)
    # print(f"Time to: {time_to}")
    time_from = time_to - datetime.timedelta(days=30)
    # print(f"Time from: {time_from}")
    usage_client = oci.usage_api.UsageapiClient(config)

    output = [('Record Type', 'Service', 'Compartment or Status',
               'Region or Subscription ID', 'Amount', 'Currency')]

    request = oci.usage_api.models.RequestSummarizedUsagesDetails(
        tenant_id=config['tenancy'],
        time_usage_started=time_from,
        time_usage_ended=time_to,
        granularity='MONTHLY',
        is_aggregate_by_time=False,
        query_type='COST',
        compartment_depth=6.0,
        # Optional but recommended to set explicitly
        group_by=["service", "region", "compartmentName"]
    )

    response = usage_client.request_summarized_usages(
        request_summarized_usages_details=request
    ).data

    totals_by_currency = {}
    for item in response.items:
        service = item.service
        cost = float(item.computed_amount)
        currency = item.currency
        compartment_name = item.compartment_name
        region = item.region
        output.append(
            ('Cost', service, compartment_name, region, cost, currency))
        totals_by_currency[currency] = totals_by_currency.get(
            currency, 0.0) + cost

    for currency, total_cost in totals_by_currency.items():
        output.append(('Cost total', '', '', '', total_cost, currency))

    subscription_client = oci.onesubscription.SubscribedServiceClient(config)
    org_subscription_client = oci.onesubscription.OrganizationSubscriptionClient(
        config)
    org_subscription_details = org_subscription_client.list_organization_subscriptions(
        compartment_id=config['tenancy']).data
    for subscription in org_subscription_details:
        subscription_details = subscription_client.list_subscribed_services(
            compartment_id=config['tenancy'], subscription_id=subscription.id).data
        for subscribed_service in subscription_details:
            output.append(('Subscription', subscribed_service.service_name,
                          subscribed_service.lifecycle_state, subscription.id, '', ''))

    if not response.items:
        print("No usage data found.")
    print("30-day Cost Summary Report is fetched successfully.")
    return output


# Load config from ~/.oci/config
# Update the profile_name parameter with the desired profile name from your OCI config file
config = oci.config.from_file(profile_name='')

cost_calculation(config)

# cost_calculation_data = cost_calculation(config)
# print(cost_calculation_data)
