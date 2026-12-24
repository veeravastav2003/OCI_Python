import oci
import pandas as pd
from datetime import date

# Enter the relevant profile name to fetch the Cloud Guard Score and Recommendations
profiles = ['']


for profile in profiles:
    try:
        config = oci.config.from_file(profile_name=profile)
        cloud_guard_data = []
        cloud_guard_score = [
            ('Customer', 'Security_rating', 'Security_Score', 'Validated_on')]
        cloud_guard_client = oci.cloud_guard.CloudGuardClient(config)
        list_problems = oci.pagination.list_call_get_all_results(
            cloud_guard_client.list_problems, config['tenancy'], compartment_id_in_subtree=True, access_level='ACCESSIBLE').data
        for problem in list_problems:
            get_problem_details = cloud_guard_client.get_problem(
                problem_id=problem.id).data
            cloud_guard_data.append((problem.detector_id, problem.detector_rule_id, get_problem_details.additional_details,
                                    problem.labels, problem.resource_type, problem.resource_name, problem.risk_level))

        #     cloud_guard_data.append((problem.detector_id,problem.detector_rule_id,problem.labels,problem.resource_type,problem.resource_name,problem.risk_level))

        cloud_guard_data.insert(0, ('Problem_name', 'Problem_description', 'Additional details',
                                'Labels', 'Problem_Effected_Resouce_Type', 'Problem_Effected_Resouce_Type', 'Risk_level'))
        score = cloud_guard_client.request_security_scores(
            compartment_id=config['tenancy']).data
        # print(score)
        for cg_score in score.items:
            cloud_guard_score.append(
                (profile, cg_score.security_rating, cg_score.security_score, date.today()))

        df1 = pd.DataFrame(cloud_guard_data)
        df2 = pd.DataFrame(cloud_guard_score)

        with pd.ExcelWriter(f"{profile}_Cloud_Guard_Score_and_Recommendations.xlsx", engine="openpyxl") as writer:
            df1.to_excel(
                writer, sheet_name="Cloud Guard Recommendations", index=False)
            df2.to_excel(writer, sheet_name="Cloud Guard Score", index=False)

        print(f'{profile} Data is successfully created')

    except Exception as e:
        print(f'Error {e}')
