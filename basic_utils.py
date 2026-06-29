def combine_service_info(service_name:str,service_version:str) -> str:
    processed_version = service_version.strip().replace(".","_")
    processed_name = service_name.strip().replace(" ","_")
    return processed_name+"_v"+processed_version
