# orca-b39a0a56, raw

- System: ts
- True cause: ts-admin-basic-info-service (code_slow)
- Cost: $0.0194 for 21 calls, 34.2 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | ts-admin-basic-info-service (code_slow) | yes | yes |
| 2 | ts-admin-basic-info-service (code_slow) | yes | yes |
| 3 | ts-admin-basic-info-service (code_slow) | yes | yes |

## What users noticed

Users report slow or failing requests on ts-ui-dashboard. Page 1: 0.0% failing before, 0.0% after; 90% finished within 0.0112 s before, 1.68 s after. Page 2: 16 requests before, none after. Page 3: 16 requests before, none after

## Evidence shown (293 lines)

```text
log [ts-admin-basic-info-service] INFO [modifyContacts][Modify Contacts by admin][Contacts name:King Desmond West] (similar lines: 0 before, 1 after) (at 1777700262)
log [ts-admin-order-service] INFO [addOrder][ADD ORDER][request info: Order(id=, boughtDate=1987-02-26, travelDate=2026-05-11 05:37:00, travelTime=16:34:38, accountId=<ID>, contactsName=Lord Osbaldo Watsica, documentType=0, contactsDocumentNumber=DocumentNumber_One, trainNumber=Z837, coachNumber=8, seatClass=2, seatNumber=1, from=na (similar lines: 0 before, 1 after) (at 1777700220)
log [ts-admin-route-service] INFO [checkStationsExists][Check Stations Exists][stationNames: [beijing, jinan, shijiazhuang]] (similar lines: 0 before, 1 after) (at 1777700223)
log [ts-admin-route-service] ERROR [createAndModifyRoute][receive response][Get status error][response code: 200] (similar lines: 41 before, 14 after) (at 1777700223)
log [ts-admin-route-service] ERROR [getAllRoutes][receive response][Get routes error][response code: 200] (similar lines: 68 before, 21 after) (at 1777700223)
log [ts-admin-route-service] ERROR [deleteRoute][response response][Delete error][response code: 200] (similar lines: 22 before, 2 after) (at 1777700230)
log [ts-admin-travel-service] INFO [checkStationsExists][Check Stations Exists][stationNames: [xuzhou, wuxi]] (similar lines: 0 before, 1 after) (at 1777700231)
log [ts-admin-travel-service] WARN [getRouteByRouteId][Get Route By Id Failed][Fail msg: No content with the routeId] (similar lines: 16 before, 10 after) (at 1777700231)
log [ts-admin-user-service] INFO UPDATE USER: UserDto(userId=<ID>, userName=qTCCueX, password=lRpEnFghIuJdOggngRnJieLARVkLFABAYQgNVsZVdVLEvmUiUr, gender=1, documentType=0, documentNum=6011162579752512, email=bwfDvQL@BnNTaid.info) (similar lines: 0 before, 1 after) (at 1777700215)
log [ts-auth-service] INFO Login request of username: fdse_microservice (similar lines: 1458 before, 808 after) (at 1777700212)
log [ts-basic-service] INFO [checkStationsExists][Check Stations Exists][stationNames: [nanjing, wuxi]] (similar lines: 0 before, 20 after) (at 1777700212)
log [ts-basic-service] WARN [getRoutesByRouteIds][Get Route By Ids Failed][Fail msg: No content with the routeIds] (similar lines: 578 before, 462 after) (at 1777700212)
log [ts-config-service] INFO [queryAll][Query all config success] (similar lines: 53 before, 23 after) (at 1777700229)
log [ts-consign-service] INFO [findByAccountId][Find consign by account id][id: <ID>] (similar lines: 113 before, 68 after) (at 1777700213)
log [ts-contacts-service] INFO Response(status=1, msg=Success, data=Contacts(id=<ID>, accountId=<ID>, name=King Pablo Hagenes, documentType=1, documentNumber=6011796650895981, phoneNumber=491-028-3756)) (similar lines: 0 before, 1 after) (at 1777700262)
log [ts-order-other-service] INFO [updateOrder][Admin Update Order][Order Info:Order(id=<ID>, boughtDate=1974-05-08, travelDate=2026-05-20 05:37:00, travelTime=14:34:01, accountId=<ID>, contactsName=Lord Dante Dickens, documentType=1, contactsDocumentNumber=DocumentNumber_Two, trainNumber=Z837, coachNumber=4, seatClass=2, seatNumber (similar lines: 0 before, 1 after) (at 1777700220)
log [ts-order-service] INFO [updateOrder][Admin Update Order][Order Info:Order(id=<ID>, boughtDate=1985-06-05, travelDate=2026-05-09 05:37:51, travelTime=14:28:50, accountId=<ID>, contactsName=Lord Friedrich Haag, documentType=0, contactsDocumentNumber=DocumentNumber_Two, trainNumber=D583, coachNumber=7, seatClass=2, seatNumbe (similar lines: 0 before, 1 after) (at 1777700271)
log [ts-price-service] INFO [findAllPriceConfig][Query all prices] (similar lines: 54 before, 23 after) (at 1777700250)
log [ts-price-service] WARN [findAllPriceConfig][Find all price config warn][No Content] (similar lines: 54 before, 23 after) (at 1777700250)
log [ts-route-plan-service] INFO [searchQuickestResult][Get Quickest Routes][From: shijiazhuang, To: shanghaihongqiao, Num: 5, Date: 2026-05-05] (similar lines: 104 before, 65 after) (at 1777700212)
log [ts-route-service] ERROR [getRouteById][Find route error][Route not found][RouteIds: [<ID>, <ID>, <ID>, <ID>, <ID>]] (similar lines: 540 before, 479 after) (at 1777700212)
log [ts-route-service] ERROR [getRouteById][Find route error][Route not found][RouteId: <ID>] (similar lines: 545 before, 395 after) (at 1777700219)
log [ts-route-service] INFO [getRouteById][Query route by id][RouteId: [<ID>, <ID>, <ID>, <ID>, <ID>]] (similar lines: 733 before, 479 after) (at 1777700212)
log [ts-station-service] INFO [queryForIdBatch][Query stations for id batch][StationNameNumbers: 2] (similar lines: 775 before, 467 after) (at 1777700212)
log [ts-station-service] ERROR [create][Create station error][Already exists][StationId: <ID>] (similar lines: 14 before, 2 after) (at 1777700299)
log [ts-train-service] INFO [retrieveByNames][Retrieve train][TrainTypeNames: [TeKuai, ZhiDa, KuaiSu]] (similar lines: 365 before, 224 after) (at 1777700212)
log [ts-travel-plan-service] WARN [getQuickest][Get quickest trip warn][Route Plan Result Units: No Content] (similar lines: 96 before, 68 after) (at 1777700212)
log [ts-travel-plan-service] INFO [getQuickest][Search Quickest][start: shijiazhuang,end: shanghaihongqiao,time: 2026-05-05] (similar lines: 102 before, 68 after) (at 1777700212)
log [ts-travel-plan-service] WARN [getCheapest][Get cheapest trip warn][Route Plan Result Units: No Content] (similar lines: 107 before, 57 after) (at 1777700213)
log [ts-travel-plan-service] WARN [getMinStation][Get min stations trip warn][Route Plan Result Units: No Content] (similar lines: 93 before, 44 after) (at 1777700215)
log [ts-travel-service] INFO [getTicketsByBatch][Ts-basic-service response status is 0][response is: Response(status=0, msg=all routes don't exist, data=null)] (similar lines: 391 before, 221 after) (at 1777700212)
log [ts-travel2-service] ERROR [getRouteByRouteId][Get Route By Id Fail][Route not found][RouteId: <ID>] (similar lines: 227 before, 160 after) (at 1777700219)
log [ts-travel2-service] INFO [getTicketsByBatch][Ts-basic-service response status is 0][response is: Response(status=0, msg=all routes don't exist, data=null)] (similar lines: 340 before, 238 after) (at 1777700212)
log [ts-user-service] INFO [getUserByUserId][Get user by user id][UserId: <ID>] (similar lines: 1400 before, 822 after) (at 1777700212)
log [ts-verification-code-service] INFO [verifyCode][receivedCode: 0IJY3l] (similar lines: 0 before, 1 after) (at 1777700212)
log [ts-verification-code-service] WARN [verifyCode][Verify code warn][Cookie not found][Path Info: null] (similar lines: 2934 before, 1697 after) (at 1777700212)
log [ts-verification-code-service] WARN [verifyCode][Get image code warn][Code not found][CookieId: 69BF9F08F4AF44078DB6E7E6EB7FE7C5] (similar lines: 2934 before, 1697 after) (at 1777700212)
service ts-avatar-service: no CPU or memory readings after 1777700212
service ts-preserve-service: no CPU or memory readings after 1777700212
metric ts-admin-travel-service_cpu: mean 0.01665 in the 5min before 1777700212, 0.008852 in the 5min after
metric ts-admin-route-service_workload: mean 0.28 in the 5min before 1777700212, 0.1137 in the 5min after
metric ts-admin-route-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-admin-route-service_latency-50: mean 0.01312 in the 5min before 1777700212, 0.01416 in the 5min after
metric ts-admin-route-service_latency-90: mean 0.01603 in the 5min before 1777700212, 0.01686 in the 5min after
metric ts-admin-travel-service_workload: mean 0.1866 in the 5min before 1777700212, 0.1238 in the 5min after
metric ts-admin-travel-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-admin-travel-service_latency-50: mean 0.05618 in the 5min before 1777700212, 0.04748 in the 5min after
metric ts-admin-travel-service_latency-90: mean 0.07005 in the 5min before 1777700212, 0.05399 in the 5min after
metric ts-admin-user-service_workload: mean 0.2533 in the 5min before 1777700212, 0.291 in the 5min after
metric ts-admin-user-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-admin-travel-service_mem: mean 4.604e+08 in the 5min before 1777700212, 4.672e+08 in the 5min after
metric ts-admin-user-service_latency-50: mean 0.00971 in the 5min before 1777700212, 0.009953 in the 5min after
metric ts-admin-user-service_latency-90: mean 0.08887 in the 5min before 1777700212, 0.08636 in the 5min after
metric ts-auth-service_workload: mean 3.893 in the 5min before 1777700212, 2.867 in the 5min after
metric ts-auth-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-auth-service_latency-50: mean 0.076 in the 5min before 1777700212, 0.07502 in the 5min after
metric ts-auth-service_latency-90: mean 0.07796 in the 5min before 1777700212, 0.07637 in the 5min after
metric ts-basic-service_workload: mean 1.853 in the 5min before 1777700212, 1 in the 5min after
metric ts-basic-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-basic-service_latency-50: mean 0.01428 in the 5min before 1777700212, 0.01214 in the 5min after
metric ts-basic-service_latency-90: mean 0.01791 in the 5min before 1777700212, 0.01392 in the 5min after
metric ts-admin-user-service_cpu: mean 0.0236 in the 5min before 1777700212, 0.01032 in the 5min after
metric ts-config-service_workload: mean 0.2833 in the 5min before 1777700212, 0.0736 in the 5min after
metric ts-config-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-config-service_latency-50: mean 0.004138 in the 5min before 1777700212, 0.004518 in the 5min after
metric ts-config-service_latency-90: mean 0.004981 in the 5min before 1777700212, 0.004732 in the 5min after
metric ts-consign-service_workload: mean 0.2033 in the 5min before 1777700212, 0.1639 in the 5min after
metric ts-consign-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-consign-service_latency-50: mean 0.006462 in the 5min before 1777700212, 0.005814 in the 5min after
metric ts-consign-service_latency-90: mean 0.007914 in the 5min before 1777700212, 0.00605 in the 5min after
metric ts-contacts-service_workload: mean 0.17 in the 5min before 1777700212, 0.09367 in the 5min after
metric ts-contacts-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-admin-user-service_mem: mean 4.463e+08 in the 5min before 1777700212, 4.534e+08 in the 5min after
metric ts-contacts-service_latency-50: mean 0.005867 in the 5min before 1777700212, 0.005541 in the 5min after
metric ts-contacts-service_latency-90: mean 0.006646 in the 5min before 1777700212, 0.006034 in the 5min after
metric ts-food-service_workload: mean 0.04999 in the 5min before 1777700212, 0 in the 5min after
metric ts-order-other-service_workload: mean 1.776 in the 5min before 1777700212, 1.428 in the 5min after
metric ts-order-other-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-order-other-service_latency-50: mean 0.002404 in the 5min before 1777700212, 0.001972 in the 5min after
metric ts-order-other-service_latency-90: mean 0.003754 in the 5min before 1777700212, 0.002877 in the 5min after
metric ts-order-service_workload: mean 1.563 in the 5min before 1777700212, 1.121 in the 5min after
metric ts-order-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-order-service_latency-50: mean 0.003502 in the 5min before 1777700212, 0.003258 in the 5min after
metric ts-assurance-service_cpu: mean 0.001453 in the 5min before 1777700212, 0.001066 in the 5min after
metric ts-order-service_latency-90: mean 0.004485 in the 5min before 1777700212, 0.00406 in the 5min after
metric ts-price-service_workload: mean 0.1733 in the 5min before 1777700212, 0.08029 in the 5min after
metric ts-price-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-price-service_latency-50: mean 0.005939 in the 5min before 1777700212, 0.005834 in the 5min after
metric ts-price-service_latency-90: mean 0.006381 in the 5min before 1777700212, 0.006055 in the 5min after
metric ts-route-plan-service_workload: mean 0.5832 in the 5min before 1777700212, 0.5486 in the 5min after
metric ts-route-plan-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-route-plan-service_latency-50: mean 0.04223 in the 5min before 1777700212, 0.03766 in the 5min after
metric ts-route-plan-service_latency-90: mean 0.05577 in the 5min before 1777700212, 0.04233 in the 5min after
metric ts-route-service_workload: mean 3.873 in the 5min before 1777700212, 3.399 in the 5min after
metric ts-assurance-service_mem: mean 5.236e+08 in the 5min before 1777700212, 5.235e+08 in the 5min after
metric ts-route-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-route-service_latency-50: mean 0.002253 in the 5min before 1777700212, 0.001866 in the 5min after
metric ts-route-service_latency-90: mean 0.008336 in the 5min before 1777700212, 0.01132 in the 5min after
metric ts-seat-service_workload: mean 0.1266 in the 5min before 1777700212, 0 in the 5min after
metric ts-station-service_workload: mean 1.47 in the 5min before 1777700212, 1.867 in the 5min after
metric ts-station-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-station-service_latency-50: mean 0.00283 in the 5min before 1777700212, 0.002478 in the 5min after
metric ts-station-service_latency-90: mean 0.003806 in the 5min before 1777700212, 0.003035 in the 5min after
metric ts-train-food-service_workload: mean 0.03666 in the 5min before 1777700212, 0 in the 5min after
metric ts-train-service_workload: mean 3.15 in the 5min before 1777700212, 2.603 in the 5min after
metric ts-auth-service_cpu: mean 0.7832 in the 5min before 1777700212, 0.6431 in the 5min after
metric ts-train-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-train-service_latency-50: mean 0.001816 in the 5min before 1777700212, 0.00156 in the 5min after
metric ts-train-service_latency-90: mean 0.002818 in the 5min before 1777700212, 0.002537 in the 5min after
metric ts-travel-plan-service_workload: mean 0.5332 in the 5min before 1777700212, 0.4717 in the 5min after
metric ts-travel-plan-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-travel-plan-service_latency-50: mean 0.04587 in the 5min before 1777700212, 0.04166 in the 5min after
metric ts-travel-plan-service_latency-90: mean 0.05702 in the 5min before 1777700212, 0.04766 in the 5min after
metric ts-travel-service_workload: mean 0.8432 in the 5min before 1777700212, 0.639 in the 5min after
metric ts-travel-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-travel-service_latency-50: mean 0.01956 in the 5min before 1777700212, 0.018 in the 5min after
metric ts-auth-service_mem: mean 5.784e+08 in the 5min before 1777700212, 5.909e+08 in the 5min after
metric ts-travel-service_latency-90: mean 0.02507 in the 5min before 1777700212, 0.02339 in the 5min after
metric ts-travel2-service_workload: mean 0.8899 in the 5min before 1777700212, 1.047 in the 5min after
metric ts-travel2-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-travel2-service_latency-50: mean 0.01988 in the 5min before 1777700212, 0.01581 in the 5min after
metric ts-travel2-service_latency-90: mean 0.02726 in the 5min before 1777700212, 0.0191 in the 5min after
metric ts-ui-dashboard_workload: mean 14.35 in the 5min before 1777700212, 12.29 in the 5min after
metric ts-ui-dashboard_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-ui-dashboard_latency-50: mean 0.003871 in the 5min before 1777700212, 0.003318 in the 5min after
metric ts-ui-dashboard_latency-90: mean 0.07649 in the 5min before 1777700212, 0.07546 in the 5min after
metric ts-user-service_workload: mean 2.293 in the 5min before 1777700212, 1.723 in the 5min after
metric ts-basic-service_cpu: mean 0.0524 in the 5min before 1777700212, 0.02405 in the 5min after
metric ts-user-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-user-service_latency-50: mean 0.001904 in the 5min before 1777700212, 0.001459 in the 5min after
metric ts-user-service_latency-90: mean 0.003034 in the 5min before 1777700212, 0.00266 in the 5min after
metric ts-verification-code-service_workload: mean 5.073 in the 5min before 1777700212, 3.747 in the 5min after
metric ts-verification-code-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-verification-code-service_latency-50: mean 0.001108 in the 5min before 1777700212, 0.0009414 in the 5min after
metric ts-verification-code-service_latency-90: mean 0.001548 in the 5min before 1777700212, 0.001268 in the 5min after
metric ts-basic-service_mem: mean 5.04e+08 in the 5min before 1777700212, 5.164e+08 in the 5min after
metric mysql_cpu: mean 0.01852 in the 5min before 1777700212, 0.01828 in the 5min after
metric ts-cancel-service_cpu: mean 0.001341 in the 5min before 1777700212, 0.001299 in the 5min after
metric ts-cancel-service_mem: mean 4.658e+08 in the 5min before 1777700212, 4.656e+08 in the 5min after
metric ts-config-service_cpu: mean 0.0116 in the 5min before 1777700212, 0.003565 in the 5min after
metric ts-config-service_mem: mean 6.034e+08 in the 5min before 1777700212, 6.096e+08 in the 5min after
metric ts-consign-price-service_cpu: mean 0.001688 in the 5min before 1777700212, 0.001549 in the 5min after
metric ts-consign-price-service_mem: mean 5.554e+08 in the 5min before 1777700212, 5.554e+08 in the 5min after
metric ts-consign-service_cpu: mean 0.0163 in the 5min before 1777700212, 0.01268 in the 5min after
metric ts-consign-service_mem: mean 7.844e+08 in the 5min before 1777700212, 7.925e+08 in the 5min after
metric ts-contacts-service_cpu: mean 0.009524 in the 5min before 1777700212, 0.007545 in the 5min after
metric ts-contacts-service_mem: mean 5.622e+08 in the 5min before 1777700212, 5.636e+08 in the 5min after
metric mysql_mem: mean 3.879e+08 in the 5min before 1777700212, 3.879e+08 in the 5min after
metric ts-delivery-service_cpu: mean 0.001848 in the 5min before 1777700212, 0.001691 in the 5min after
metric ts-delivery-service_mem: mean 5.428e+08 in the 5min before 1777700212, 5.427e+08 in the 5min after
metric ts-execute-service_cpu: mean 0.001679 in the 5min before 1777700212, 0.001489 in the 5min after
metric ts-execute-service_mem: mean 4.135e+08 in the 5min before 1777700212, 4.134e+08 in the 5min after
metric ts-food-delivery-service_cpu: mean 0.001395 in the 5min before 1777700212, 0.00137 in the 5min after
metric ts-food-delivery-service_mem: mean 6.082e+08 in the 5min before 1777700212, 6.081e+08 in the 5min after
metric ts-food-service_cpu: mean 0.001999 in the 5min before 1777700212, 0.001282 in the 5min after
metric ts-food-service_mem: mean 6.016e+08 in the 5min before 1777700212, 6.015e+08 in the 5min after
metric ts-inside-payment-service_cpu: mean 0.002148 in the 5min before 1777700212, 0.001436 in the 5min after
metric ts-inside-payment-service_mem: mean 5.361e+08 in the 5min before 1777700212, 5.361e+08 in the 5min after
metric ts-admin-basic-info-service_cpu: mean 0.02081 in the 5min before 1777700212, 0.01392 in the 5min after
metric ts-news-service_cpu: mean 1.707e-05 in the 5min before 1777700212, 1.619e-05 in the 5min after
metric ts-news-service_mem: mean 7.737e+06 in the 5min before 1777700212, 7.737e+06 in the 5min after
metric ts-notification-service_cpu: mean 0.001925 in the 5min before 1777700212, 0.001574 in the 5min after
metric ts-notification-service_mem: mean 5.638e+08 in the 5min before 1777700212, 5.637e+08 in the 5min after
metric ts-order-other-service_cpu: mean 0.03175 in the 5min before 1777700212, 0.01983 in the 5min after
metric ts-order-other-service_mem: mean 5.656e+08 in the 5min before 1777700212, 5.694e+08 in the 5min after
metric ts-order-service_cpu: mean 0.03454 in the 5min before 1777700212, 0.02281 in the 5min after
metric ts-order-service_mem: mean 6.441e+08 in the 5min before 1777700212, 6.47e+08 in the 5min after
metric ts-payment-service_cpu: mean 0.00205 in the 5min before 1777700212, 0.001822 in the 5min after
metric ts-payment-service_mem: mean 5.237e+08 in the 5min before 1777700212, 5.236e+08 in the 5min after
metric ts-admin-basic-info-service_mem: mean 5.026e+08 in the 5min before 1777700212, 5.098e+08 in the 5min after
metric ts-preserve-other-service_cpu: mean 0.001246 in the 5min before 1777700212, 0.001074 in the 5min after
metric ts-preserve-other-service_mem: mean 4.03e+08 in the 5min before 1777700212, 4.029e+08 in the 5min after
metric ts-price-service_cpu: mean 0.01027 in the 5min before 1777700212, 0.005474 in the 5min after
metric ts-price-service_mem: mean 5.819e+08 in the 5min before 1777700212, 5.805e+08 in the 5min after
metric ts-rebook-service_cpu: mean 0.00135 in the 5min before 1777700212, 0.001306 in the 5min after
metric ts-rebook-service_mem: mean 4.459e+08 in the 5min before 1777700212, 4.457e+08 in the 5min after
metric ts-route-plan-service_cpu: mean 0.02962 in the 5min before 1777700212, 0.01896 in the 5min after
metric ts-route-plan-service_mem: mean 4.77e+08 in the 5min before 1777700212, 4.883e+08 in the 5min after
metric ts-route-service_cpu: mean 0.07096 in the 5min before 1777700212, 0.04864 in the 5min after
metric ts-route-service_mem: mean 5.937e+08 in the 5min before 1777700212, 5.995e+08 in the 5min after
metric ts-admin-order-service_cpu: mean 0.01454 in the 5min before 1777700212, 0.01004 in the 5min after
metric ts-seat-service_cpu: mean 0.004108 in the 5min before 1777700212, 0.001273 in the 5min after
metric ts-seat-service_mem: mean 5.823e+08 in the 5min before 1777700212, 5.829e+08 in the 5min after
metric ts-security-service_cpu: mean 0.002109 in the 5min before 1777700212, 0.00166 in the 5min after
metric ts-security-service_mem: mean 5.413e+08 in the 5min before 1777700212, 5.413e+08 in the 5min after
metric ts-station-food-service_cpu: mean 0.001617 in the 5min before 1777700212, 0.001513 in the 5min after
metric ts-station-food-service_mem: mean 5.224e+08 in the 5min before 1777700212, 5.224e+08 in the 5min after
metric ts-station-service_cpu: mean 0.04296 in the 5min before 1777700212, 0.0235 in the 5min after
metric ts-station-service_mem: mean 5.715e+08 in the 5min before 1777700212, 5.723e+08 in the 5min after
metric ts-ticket-office-service_cpu: mean 3.279e-06 in the 5min before 1777700212, 2.756e-06 in the 5min after
metric ts-ticket-office-service_mem: mean 9.367e+07 in the 5min before 1777700212, 9.367e+07 in the 5min after
metric ts-admin-order-service_mem: mean 4.767e+08 in the 5min before 1777700212, 4.832e+08 in the 5min after
metric ts-train-food-service_cpu: mean 0.008033 in the 5min before 1777700212, 0.001071 in the 5min after
metric ts-train-food-service_mem: mean 5.201e+08 in the 5min before 1777700212, 5.24e+08 in the 5min after
metric ts-train-service_cpu: mean 0.04746 in the 5min before 1777700212, 0.03012 in the 5min after
metric ts-train-service_mem: mean 6.111e+08 in the 5min before 1777700212, 6.066e+08 in the 5min after
metric ts-travel-plan-service_cpu: mean 0.02398 in the 5min before 1777700212, 0.01402 in the 5min after
metric ts-travel-plan-service_mem: mean 4.814e+08 in the 5min before 1777700212, 4.856e+08 in the 5min after
metric ts-travel-service_cpu: mean 0.0431 in the 5min before 1777700212, 0.02501 in the 5min after
metric ts-travel-service_mem: mean 5.763e+08 in the 5min before 1777700212, 5.787e+08 in the 5min after
metric ts-travel2-service_cpu: mean 0.04341 in the 5min before 1777700212, 0.02897 in the 5min after
metric ts-travel2-service_mem: mean 6.623e+08 in the 5min before 1777700212, 6.712e+08 in the 5min after
metric ts-admin-route-service_cpu: mean 0.01641 in the 5min before 1777700212, 0.007003 in the 5min after
metric ts-ui-dashboard_cpu: mean 0.02322 in the 5min before 1777700212, 0.01969 in the 5min after
metric ts-ui-dashboard_mem: mean 3.105e+07 in the 5min before 1777700212, 3.241e+07 in the 5min after
metric ts-user-service_cpu: mean 0.04808 in the 5min before 1777700212, 0.03437 in the 5min after
metric ts-user-service_mem: mean 5.653e+08 in the 5min before 1777700212, 5.729e+08 in the 5min after
metric ts-verification-code-service_cpu: mean 0.04494 in the 5min before 1777700212, 0.02591 in the 5min after
metric ts-verification-code-service_mem: mean 4.634e+08 in the 5min before 1777700212, 4.667e+08 in the 5min after
metric ts-voucher-service_cpu: mean 0.0002163 in the 5min before 1777700212, 0.0002237 in the 5min after
metric ts-voucher-service_mem: mean 4.148e+07 in the 5min before 1777700212, 4.148e+07 in the 5min after
metric ts-wait-order-service_cpu: mean 0.002041 in the 5min before 1777700212, 0.001533 in the 5min after
metric ts-wait-order-service_mem: mean 4.763e+08 in the 5min before 1777700212, 4.843e+08 in the 5min after
metric ts-admin-route-service_mem: mean 4.666e+08 in the 5min before 1777700212, 4.736e+08 in the 5min after
metric ts1_cpu: mean 0.003614 in the 5min before 1777700212, 0.00384 in the 5min after
metric ts1_mem: mean 1.38e+08 in the 5min before 1777700212, 1.381e+08 in the 5min after
metric ts-admin-basic-info-service_workload: mean 0.5532 in the 5min before 1777700212, 0.4382 in the 5min after
metric ts-admin-basic-info-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-admin-basic-info-service_latency-50: mean 0.007399 in the 5min before 1777700212, 0.006362 in the 5min after
metric ts-admin-basic-info-service_latency-90: mean 0.01024 in the 5min before 1777700212, 1.682 in the 5min after
metric ts-admin-order-service_workload: mean 0.2 in the 5min before 1777700212, 0.1539 in the 5min after
metric ts-admin-order-service_error: mean 0 in the 5min before 1777700212, 0 in the 5min after
metric ts-admin-order-service_latency-50: mean 0.009358 in the 5min before 1777700212, 0.008711 in the 5min after
metric ts-admin-order-service_latency-90: mean 0.01526 in the 5min before 1777700212, 0.01324 in the 5min after
call [ts-admin-basic-info-service -> ts-config-service] 0.0% failing before, 0.0% after; 90% finished within 0.00665 s before, 0.00478 s after
call [ts-admin-basic-info-service -> ts-contacts-service] 0.0% failing before, 0.0% after; 90% finished within 0.00876 s before, 0.00608 s after
call [ts-admin-basic-info-service -> ts-price-service] 0.0% failing before, 0.0% after; 90% finished within 0.0066 s before, 0.00631 s after
call [ts-admin-basic-info-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00485 s before, 0.00404 s after
call [ts-admin-basic-info-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.0034 s before, 0.00331 s after
call [ts-admin-order-service -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00621 s before, 0.00574 s after
call [ts-admin-order-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00522 s before, 0.005 s after
call [ts-admin-route-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00869 s before, 0.0128 s after
call [ts-admin-route-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00702 s before, 0.00626 s after
call [ts-admin-travel-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0021 s before, 0.00177 s after
call [ts-admin-travel-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00506 s before, 0.00408 s after
call [ts-admin-travel-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.002 s before, 0.00177 s after
call [ts-admin-travel-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0319 s before, 0.0275 s after
call [ts-admin-travel-service -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.0302 s before, 0.0232 s after
call [ts-admin-user-service -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.085 s before, 0.0833 s after
call [ts-auth-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000292 s before, 0.000278 s after
call [ts-auth-service -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.0015 s before, 0.00123 s after
call [ts-basic-service -> ts-price-service] 17 requests before, none after
call [ts-basic-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00391 s before, 0.00328 s after
call [ts-basic-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00481 s before, 0.00397 s after
call [ts-basic-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.0038 s before, 0.00334 s after
call [ts-config-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000263 s before, 0.00025 s after
call [ts-consign-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000877 s before, 0.000394 s after
call [ts-contacts-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000353 s before, 0.000591 s after
call [ts-food-service -> ts-train-food-service] 15 requests before, none after
call [ts-order-other-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000357 s before, 0.000323 s after
call [ts-order-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000904 s before, 0.000864 s after
call [ts-price-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000358 s before, 0.000328 s after
call [ts-route-plan-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00654 s before, 0.00788 s after
call [ts-route-plan-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0251 s before, 0.0205 s after
call [ts-route-plan-service -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.0247 s before, 0.0195 s after
call [ts-route-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000149 s before, 0.000124 s after
call [ts-seat-service -> ts-config-service] 38 requests before, none after
call [ts-seat-service -> ts-order-other-service] 38 requests before, none after
call [ts-station-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000385 s before, 0.000374 s after
call [ts-train-food-service -> mysql] 11 requests before, none after
call [ts-train-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000319 s before, 0.0003 s after
call [ts-travel-plan-service -> ts-route-plan-service] 0.0% failing before, 0.0% after; 90% finished within 0.0524 s before, 0.0444 s after
call [ts-travel-plan-service -> ts-seat-service] 2 requests before, none after
call [ts-travel-plan-service -> ts-train-service] 4 requests before, none after
call [ts-travel-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000253 s before, 0.000221 s after
call [ts-travel-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0173 s before, 0.0157 s after
call [ts-travel-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00255 s before, 0.00257 s after
call [ts-travel-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00244 s before, 0.00214 s after
call [ts-travel2-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000289 s before, 0.000237 s after
call [ts-travel2-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0194 s before, 0.0148 s after
call [ts-travel2-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00219 s before, 0.00178 s after
call [ts-travel2-service -> ts-seat-service] 25 requests before, none after
call [ts-travel2-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00203 s before, 0.00139 s after
call [ts-ui-dashboard -> ts-admin-basic-info-service] 0.0% failing before, 0.0% after; 90% finished within 0.0104 s before, 1.68 s after
call [ts-ui-dashboard -> ts-admin-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.0162 s before, 0.0143 s after
call [ts-ui-dashboard -> ts-admin-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0164 s before, 0.0163 s after
call [ts-ui-dashboard -> ts-admin-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.071 s before, 0.0551 s after
call [ts-ui-dashboard -> ts-admin-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.0892 s before, 0.0864 s after
call [ts-ui-dashboard -> ts-auth-service] 0.0% failing before, 0.0% after; 90% finished within 0.0781 s before, 0.0768 s after
call [ts-ui-dashboard -> ts-consign-service] 0.0% failing before, 0.0% after; 90% finished within 0.0081 s before, 0.00668 s after
call [ts-ui-dashboard -> ts-contacts-service] 6 requests before, none after
call [ts-ui-dashboard -> ts-food-service] 6 requests before, none after
call [ts-ui-dashboard -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00346 s before, 0.00291 s after
call [ts-ui-dashboard -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.0043 s before, 0.00407 s after
call [ts-ui-dashboard -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.01 s before, 0.013 s after
call [ts-ui-dashboard -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00389 s before, 0.00309 s after
call [ts-ui-dashboard -> ts-travel-plan-service] 0.0% failing before, 0.0% after; 90% finished within 0.0577 s before, 0.0464 s after
call [ts-ui-dashboard -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0252 s before, 0.0204 s after
call [ts-ui-dashboard -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.0256 s before, 0.0191 s after
call [ts-ui-dashboard -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.00268 s before, 0.00197 s after
call [ts-ui-dashboard -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.00202 s before, 0.00162 s after
call [ts-user-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000332 s before, 0.000294 s after
call [ts-user-service -> ts-auth-service] 0.0% failing before, 0.0% after; 90% finished within 0.0781 s before, 0.0777 s after
```

## Try 1

**deployments agent** at 03:41:55: 1.93 s, 13103 tokens in (0 cached), 328 out, $0.00216, status 200, stop

```json
{"finding": "No deployment-level anomaly is evident: no service shows a restart, readiness change, or missing CPU/memory readings except ts-avatar-service and ts-preserve-service, which have no CPU or memory readings after 1777700212 (both were running before). All other listed services continue to report CPU and memory after that time, with modest decreases in CPU/workload and no error-rate increase. The only latency spike is ts-admin-basic-info-service_latency-90 (0.01024 s before, 1.682 s after), matching the ts-ui-dashboard -> ts-admin-basic-info-service call (0.0104 s before, 1.68 s after), while that service's own downstream calls (ts-config-service, ts-contacts-service, ts-price-service, ts-station-service, ts-train-service) all stayed fast and 0.0% failing, and its CPU/mem readings remained normal. Several low-traffic call paths stop after 1777700212 (e.g. ts-basic-service -> ts-price-service, ts-seat-service -> ts-config-service/ts-order-other-service, ts-travel2-service -> ts-seat-service, ts-food-service -> ts-train-food-service, ts-ui-dashboard -> ts-contacts-service/ts-food-service), consistent with reduced traffic rather than service loss. Overall the evidence shows no clear deployment/restart cause; the only notable disappearance is ts-avatar-service and ts-preserve-service dropping out of CPU/memory telemetry after 1777700212.", "confidence": 0.72}
```

**monitoring agent** at 03:41:55: 1.93 s, 13103 tokens in (0 cached), 384 out, $0.00220, status 200, stop

```json
{"finding": "The symptom is isolated to ts-ui-dashboard -> ts-admin-basic-info-service: its caller-measured p90 rose from 0.0104 s to 1.68 s (0.0% failing both sides), and ts-admin-basic-info-service's own latency-90 metric rose from 0.01024 s to 1.682 s while its p50 stayed ~0.0064 s and its error rate stayed 0. Its downstream calls (ts-config-service 0.00665->0.00478 s, ts-contacts-service 0.00876->0.00608 s, ts-price-service 0.0066->0.00631 s, ts-station-service 0.00485->0.00404 s, ts-train-service 0.0034->0.00331 s) were all normal or faster, and those services' own CPU/memory/latency metrics are normal. So the delay originates inside ts-admin-basic-info-service (or on the ts-ui-dashboard-to-it path), not in its dependencies. Separately, ts-avatar-service and ts-preserve-service have no CPU or memory readings after 1777700212, and several zero-traffic edges dropped to no requests after that time (ts-basic-service->ts-price-service, ts-seat-service->ts-config-service/ts-order-other-service, ts-travel-plan-service->ts-seat-service/ts-train-service, ts-travel2-service->ts-seat-service, ts-food-service->ts-train-food-service, ts-ui-dashboard->ts-contacts-service/ts-food-service), consistent with reduced overall traffic after 1777700212 rather than with the p90 regression. No error-rate or CPU/memory saturation is evident on the slow path.", "confidence": 0.82}
```

**security agent** at 03:41:55: 1.96 s, 13097 tokens in (0 cached), 327 out, $0.00216, status 200, stop

```json
{"type": "json_object", "finding": "The only symptom that matches the user report is the slow call [ts-ui-dashboard -> ts-admin-basic-info-service], which went from 90% within 0.0104 s to 1.68 s, and ts-admin-basic-info-service's own latency-90 metric rising from 0.01024 to 1.682 s. All of ts-admin-basic-info-service's downstream calls (to ts-config-service, ts-contacts-service, ts-price-service, ts-station-service, ts-train-service) stayed fast and had 0.0% failures, so the delay is in ts-admin-basic-info-service itself rather than in its dependencies. Nothing in the authentication/permissions/credentials area explains this: ts-auth-service latency and error metrics are unchanged, calls to ts-verification-code-service are normal (the 'Cookie not found'/'Code not found' warnings are pre-existing, 2934 before vs 1697 after), and there are no new 401/403-style failures or credential errors. The ts-ui-dashboard page 2/page 3 gaps (ts-contacts-service, ts-food-service, ts-seat-service, ts-train-food-service calls with 'none after'), the disappearance of ts-avatar-service and ts-preserve-service after 1777700212, and the ERROR logs in ts-admin-route-service ('response code: 200') also show no authentication or authorization failure. No evidence of an access-control, permission or credential compromise in this data.", "confidence": 0.7}
```

**logs agent** at 03:41:55: 2.31 s, 13102 tokens in (0 cached), 513 out, $0.00227, status 200, stop

```json
{"finding": "The only latency degradation is on ts-admin-basic-info-service: its own metric ts-admin-basic-info-service_latency-90 rose from mean 0.01024 s before to 1.682 s after 1777700212 (latency-50 stayed ~0.0074 -> 0.0064), and the caller ts-ui-dashboard -> ts-admin-basic-info-service shows 90th percentile 0.0104 s before vs 1.68 s after with 0.0% failures. All of ts-admin-basic-info-service's downstream calls stayed fast and failure-free (ts-config-service 0.00478 s, ts-contacts-service 0.00608 s, ts-price-service 0.00631 s, ts-station-service 0.00404 s, ts-train-service 0.00331 s), and those downstream services' own metrics show no latency or error change (e.g. ts-config-service latency-90 0.00498 -> 0.00473, ts-contacts-service 0.00665 -> 0.00603, ts-price-service 0.00638 -> 0.00606, ts-station-service 0.00381 -> 0.00304, ts-train-service 0.00282 -> 0.00254). Logs there show no new errors: only a single new INFO modifyContacts line at 1777700262 and a single new ts-contacts-service response line; no error/warn volume increase. So the slowdown is localized to ts-admin-basic-info-service itself (or the path to it) rather than to any downstream service; its CPU actually dropped (0.0208 -> 0.0139) and workload fell (0.553 -> 0.438). Note also ts-avatar-service and ts-preserve-service have no CPU/memory readings after 1777700212, and several low-volume call paths (ts-basic-service -> ts-price-service, ts-seat-service -> ts-config-service/ts-order-other-service, ts-travel2-service -> ts-seat-service, ts-travel-plan-service -> ts-seat-service/ts-train-service, ts-food-service -> ts-train-food-service, ts-train-food-service -> mysql, ts-ui-dashboard -> ts-contacts-service/ts-food-service) show requests before and none after, consistent with reduced traffic rather than failures.", "confidence": 0.85}
```

**topology agent** at 03:41:55: 2.67 s, 13789 tokens in (0 cached), 519 out, $0.00238, status 200, stop

```json
{"finding": "The only user-visible slowdown is on ts-ui-dashboard's call to ts-admin-basic-info-service: 90th percentile rose from 0.0104 s to 1.68 s, matching the reported page degradation. ts-admin-basic-info-service's own latency-90 metric rose from 0.01024 s to 1.682 s, while its error rate stayed 0 and its workload fell (0.5532 -> 0.4382). All of its downstream calls are normal: ts-config-service (0.00665 -> 0.00478 s), ts-contacts-service (0.00876 -> 0.00608 s), ts-price-service (0.0066 -> 0.00631 s), ts-station-service (0.00485 -> 0.00404 s), ts-train-service (0.0034 -> 0.00331 s), all 0.0% failing. Those callees' own metrics are also normal (e.g. ts-config-service latency-90 0.00498 -> 0.00473 s, ts-price-service 0.00638 -> 0.00606 s, ts-station-service 0.00381 -> 0.00304 s, ts-train-service 0.00282 -> 0.00254 s), and all remain up with CPU/memory readings after 1777700212. So the fault is localized to ts-admin-basic-info-service itself (or the dashboard->ts-admin-basic-info-service edge), not to any downstream dependency. Separately, ts-avatar-service and ts-preserve-service show no CPU or memory readings after 1777700212 (they disappeared), and several edges stopped carrying traffic entirely (ts-basic-service -> ts-price-service, ts-food-service -> ts-train-food-service, ts-seat-service -> ts-config-service and -> ts-order-other-service, ts-train-food-service -> mysql, ts-travel-plan-service -> ts-seat-service and -> ts-train-service, ts-travel2-service -> ts-seat-service, ts-ui-dashboard -> ts-contacts-service and -> ts-food-service); these are consistent with the loss of ts-preserve-service/ts-avatar-service and reduced booking activity rather than a latency cause, since ts-seat-service and ts-train-food-service workloads dropped to 0 with normal latencies and no errors. No other call in the graph shows degradation.", "confidence": 0.85}
```

**main agent** at 03:41:58: 2.73 s, 2950 tokens in (0 cached), 776 out, $0.00091, status 200, stop

```json
{
  "title": "ts-admin-basic-info-service latency regression (p90 10 ms → 1.68 s)",
  "summary": "Starting about 1777700212, users of ts-ui-dashboard saw page requests degrade: 90th-percentile latency on the call to ts-admin-basic-info-service rose from 0.0104 s to 1.68 s with no request failures. The same service's own latency-90 metric rose from 0.01024 s to 1.682 s while its p50 stayed ~0.0064 s and all of its downstream dependencies stayed fast and error-free, so the delay originates inside ts-admin-basic-info-service itself. Separately, ts-avatar-service and ts-preserve-service dropped out of CPU/memory telemetry after 1777700212, but that is not on the slow path and does not explain the latency symptom.",
  "cause": "ts-admin-basic-info-service has a slow-handler fault in its own code: its self-measured ts-admin-basic-info-service_latency-90 went from 0.01024 s before to 1.682 s after 1777700212 (the caller ts-ui-dashboard -> ts-admin-basic-info-service measured 0.0104 s -> 1.68 s, 0.0% failing both sides), while its latency-50 stayed ~0.0074 -> 0.0064 s and its error rate remained 0. Its downstream calls were all normal or faster — ts-config-service 0.00665 -> 0.00478 s, ts-contacts-service 0.00876 -> 0.00608 s, ts-price-service 0.0066 -> 0.00631 s, ts-station-service 0.00485 -> 0.00404 s, ts-train-service 0.0034 -> 0.00331 s — and those callees' own metrics were unchanged (e.g. ts-config-service latency-90 0.00498 -> 0.00473 s, ts-price-service 0.00638 -> 0.00606 s, ts-station-service 0.00381 -> 0.00304 s, ts-train-service 0.00282 -> 0.00254 s). Its CPU actually dropped (0.0208 -> 0.0139), workload fell (0.5532 -> 0.4382), and there were no new errors, restarts or memory pressure, ruling out cpu_stress, memory_stress, service_down and downstream dependency faults; the p50-unchanged / p90-collapsed pattern points to a subset of requests being held back in the service's own code. The disappearance of ts-avatar-service and ts-preserve-service (no CPU or memory readings after 1777700212) and the zero-traffic edges that stopped after that time (ts-basic-service -> ts-price-service, ts-seat-service -> ts-config-service/ts-order-other-service, ts-travel-plan-service -> ts-seat-service/ts-train-service, ts-travel2-service -> ts-seat-service, ts-food-service -> ts-train-food-service, ts-train-food-service -> mysql, ts-ui-dashboard -> ts-contacts-service/ts-food-service) are consistent with reduced traffic, not with the latency regression.",
  "root_causes": [
    {
      "service": "ts-admin-basic-info-service",
      "fault_type": "code_slow"
    }
  ],
  "propagation": [
    {
      "from": "ts-admin-basic-info-service",
      "to": "ts-ui-dashboard"
    }
  ]
}
```

## Try 2

**security agent** at 03:42:03: 1.94 s, 13097 tokens in (12928 cached), 293 out, $0.00024, status 200, stop

```json
{"type": "json_object","finding": "Access-related evidence shows no authentication or permission failure: ts-auth-service login requests continue (1458 before, 808 after) with 0.0% failing and normal latency (p90 0.07796 s before, 0.07637 s after), and its calls to mysql and ts-verification-code-service are 0.0% failing. ts-verification-code-service verifyCode warnings ('Cookie not found', 'Code not found') are pre-existing and proportional (2934 before, 1697 after), and ts-user-service -> ts-auth-service is 0.0% failing. The one anomaly in my area is ts-admin-basic-info-service_latency-90 rising from 0.01024 s to 1.682 s while all its own downstream calls (ts-config-service, ts-contacts-service, ts-price-service, ts-station-service, ts-train-service) stayed fast and 0.0% failing — i.e., the slow path is inside ts-admin-basic-info-service itself (or between ts-ui-dashboard and it) rather than a credential/permission check; note ts-ui-dashboard -> ts-admin-basic-info-service also rose from 0.0104 s to 1.68 s. No evidence of credential misuse, authorization errors, or token/cookie failures causing the incident.", "confidence": 0.62}
```

**monitoring agent** at 03:42:03: 2.1 s, 13103 tokens in (12928 cached), 433 out, $0.00032, status 200, stop

```json
{"finding": "The only latency regression is on ts-admin-basic-info-service: its own latency-90 rises from mean 0.01024 s to 1.682 s, and the caller ts-ui-dashboard -> ts-admin-basic-info-service rises from 0.0104 s to 1.68 s (error rate stays 0.0% both before and after). All of ts-admin-basic-info-service's downstream calls stayed fast (ts-config-service 0.00478 s, ts-contacts-service 0.00608 s, ts-price-service 0.00631 s, ts-station-service 0.00404 s, ts-train-service 0.00331 s), and its CPU (0.02081 -> 0.01392), memory (5.026e+08 -> 5.098e+08) and workload (0.5532 -> 0.4382) all declined, with error mean 0 both before and after. So the delay is introduced in ts-admin-basic-info-service itself (or on the path to it), not in any downstream service. Separately, ts-avatar-service and ts-preserve-service have no CPU or memory readings after 1777700212, and several call paths show requests before but none after (ts-basic-service -> ts-price-service 17, ts-seat-service -> ts-config-service 38, ts-seat-service -> ts-order-other-service 38, ts-travel2-service -> ts-seat-service 25, ts-food-service -> ts-train-food-service 15, ts-train-food-service -> mysql 11, ts-travel-plan-service -> ts-seat-service 2, ts-travel-plan-service -> ts-train-service 4, ts-ui-dashboard -> ts-contacts-service 6, ts-ui-dashboard -> ts-food-service 6); these are consistent with reduced traffic after the incident rather than with CPU/memory saturation, since the remaining services' CPU and memory readings are flat or lower and error rates are 0.", "confidence": 0.72}
```

**deployments agent** at 03:42:03: 2.2 s, 13103 tokens in (12928 cached), 335 out, $0.00027, status 200, stop

```json
{"finding": "Deployment/state evidence: two services lost all CPU and memory readings after 1777700212, meaning they were gone from then on: ts-avatar-service and ts-preserve-service. No restart or readiness-change evidence appears for any other service; all other listed services still report CPU and memory after the incident time, and ts-ui-dashboard itself remained up (workload 14.35 before, 12.29 after; latency-90 0.07649 s before vs 0.07546 s after). The observed symptom is carried by the ts-ui-dashboard -> ts-admin-basic-info-service call (90% within 0.0104 s before, 1.68 s after), while ts-admin-basic-info-service's own metrics show no errors and its CPU/mem are present (cpu 0.02081 -> 0.01392, mem 5.026e+08 -> 5.098e+08); its downstream calls all stayed fast. The vanished services ts-avatar-service and ts-preserve-service do not appear in any call path for the affected ts-admin-basic-info-service endpoint in the evidence, so their disappearance is the only deployment-state anomaly but its link to the reported symptom is not shown. Note also several callers of ts-seat-service and ts-train-food-service show 0 requests after (ts-seat-service workload 0.1266 -> 0, ts-train-food-service workload 0.03666 -> 0), though both still have CPU/memory readings, so they were running but idle.", "confidence": 0.6}
```

**logs agent** at 03:42:03: 2.84 s, 13102 tokens in (12928 cached), 440 out, $0.00033, status 200, stop

```json
{"finding": "The only latency anomaly is on ts-admin-basic-info-service: its own metric ts-admin-basic-info-service_latency-90 jumps from mean 0.01024 s before 1777700212 to 1.682 s after, while latency-50 stays ~0.0064 s, error stays 0, workload actually falls (0.5532 -> 0.4382), and CPU/mem remain normal. Correspondingly, call [ts-ui-dashboard -> ts-admin-basic-info-service] went from 90% within 0.0104 s before to 1.68 s after (0.0% failing), matching the user-visible 0.0112 s -> 1.68 s symptom; all other ts-ui-dashboard downstream calls stayed fast. All of ts-admin-basic-info-service's own downstream calls (ts-config-service 0.00665->0.00478 s, ts-contacts-service 0.00876->0.00608 s, ts-price-service, ts-station-service, ts-train-service) are fast and 0.0% failing, and those services' own metrics are normal, so the slowness originates in ts-admin-basic-info-service itself (not its callees). Its logs show only one new INFO line at 1777700262 (modifyContacts) after 0 before, i.e. low traffic, with no errors. Separately, ts-avatar-service and ts-preserve-service have no CPU/memory readings after 1777700212 (gone from then on), and several low-volume call paths show 0 requests after (ts-basic-service->ts-price-service, ts-seat-service->ts-config-service/ts-order-other-service, ts-travel2-service->ts-seat-service, ts-food-service->ts-train-food-service, ts-train-food-service->mysql, ts-travel-plan-service->ts-seat-service/ts-train-service), consistent with reduced/dropped traffic rather than the dominant latency symptom. No other service shows elevated errors or latency.", "confidence": 0.85}
```

**topology agent** at 03:42:03: 2.9 s, 13789 tokens in (13568 cached), 479 out, $0.00036, status 200, stop

```json
{"finding": "The only topology-level latency regression is on the dependency ts-ui-dashboard -> ts-admin-basic-info-service: 90th percentile 0.0104 s before vs 1.68 s after, with 0.0% failures both sides. That matches the user symptom exactly (90% within 0.0112 s before, 1.68 s after on ts-ui-dashboard) and is corroborated by ts-admin-basic-info-service's own metric latency-90 rising from 0.01024 s to 1.682 s while its latency-50 stays flat (0.007399 -> 0.006362 s) and error stays 0. All of ts-admin-basic-info-service's downstream calls (to ts-config-service, ts-contacts-service, ts-price-service, ts-station-service, ts-train-service) are unchanged or faster (e.g. ts-contacts-service 0.00876 -> 0.00608 s, ts-config-service 0.00665 -> 0.00478 s), and those callees' own metrics are normal, so the stall is in ts-admin-basic-info-service itself or on the ts-ui-dashboard -> ts-admin-basic-info-service edge, not in its dependencies. Separately, ts-avatar-service and ts-preserve-service have no CPU/memory readings after 1777700212 (gone from then on), and a set of call edges drop to zero requests after the incident time: ts-basic-service -> ts-price-service (17 before), ts-seat-service -> ts-config-service (38) and -> ts-order-other-service (38), ts-train-food-service -> mysql (11), ts-travel-plan-service -> ts-seat-service (2) and -> ts-train-service (4), ts-travel2-service -> ts-seat-service (25), ts-food-service -> ts-train-food-service (15), ts-ui-dashboard -> ts-contacts-service (6) and -> ts-food-service (6). These disappearances reduce workload across many services but show no latency or error degradation on the remaining calls, so they are consistent with traffic simply no longer reaching those paths rather than with a fault propagating through them. No other service-to-service edge shows a latency or failure change.", "confidence": 0.72}
```

**main agent** at 03:42:06: 3.04 s, 2859 tokens in (384 cached), 847 out, $0.00088, status 200, stop

```json
{"title": "ts-admin-basic-info-service latency regression (p90 0.0102s -> 1.682s) affecting ts-ui-dashboard requests", "summary": "Starting at about 1777700212, requests to ts-admin-basic-info-service became slow: its own latency-90 rose from 0.01024 s to 1.682 s, and the caller ts-ui-dashboard -> ts-admin-basic-info-service went from 90% within 0.0104 s to 1.68 s, matching the user-visible 0.0112 s -> 1.68 s symptom on ts-ui-dashboard. All of ts-admin-basic-info-service's downstream calls (ts-config-service, ts-contacts-service, ts-price-service, ts-station-service, ts-train-service) stayed fast with 0.0% failures, and its CPU (0.02081 -> 0.01392) and memory (5.026e+08 -> 5.098e+08) declined, so the delay was introduced inside ts-admin-basic-info-service itself. Separately, ts-avatar-service and ts-preserve-service vanished after 1777700212 and several low-volume call edges dropped to zero requests, but these show no latency or error degradation and are not linked to the reported symptom.", "cause": "The root cause is in ts-admin-basic-info-service. Its own metric ts-admin-basic-info-service_latency-90 jumped from mean 0.01024 s before 1777700212 to 1.682 s after, while latency-50 stayed ~0.0064 s (0.007399 -> 0.006362 s), error rate stayed 0.0%, workload fell (0.5532 -> 0.4382), CPU fell (0.02081 -> 0.01392) and memory was flat (5.026e+08 -> 5.098e+08). All of its downstream calls stayed fast and 0.0% failing: ts-config-service 0.00665 -> 0.00478 s, ts-contacts-service 0.00876 -> 0.00608 s, ts-price-service 0.00631 s, ts-station-service 0.00404 s, ts-train-service 0.00331 s, and those callees' own metrics are normal. The caller edge ts-ui-dashboard -> ts-admin-basic-info-service rose from 90% within 0.0104 s to 1.68 s with 0.0% failing, while all other ts-ui-dashboard downstream calls stayed fast and ts-ui-dashboard's own latency-90 was unchanged (0.07649 s before vs 0.07546 s after). This pattern — elevated p90 with flat p50, no errors, no CPU/memory pressure, and fast callees — indicates slow code execution inside ts-admin-basic-info-service rather than a downstream, resource, or network fault. Unrelated observations: ts-avatar-service and ts-preserve-service have no CPU or memory readings after 1777700212 (gone from then on), and several low-volume edges dropped to 0 requests after the incident time (ts-basic-service -> ts-price-service 17, ts-seat-service -> ts-config-service 38 and -> ts-order-other-service 38, ts-travel2-service -> ts-seat-service 25, ts-food-service -> ts-train-food-service 15, ts-train-food-service -> mysql 11, ts-travel-plan-service -> ts-seat-service 2 and -> ts-train-service 4, ts-ui-dashboard -> ts-contacts-service 6 and -> ts-food-service 6); these are consistent with reduced traffic and show no latency or error degradation.", "root_causes": [{"service": "ts-admin-basic-info-service", "fault_type": "code_slow"}], "propagation": [{"from": "ts-admin-basic-info-service", "to": "ts-ui-dashboard"}]}
```

## Try 3

**deployments agent** at 03:42:11: 1.94 s, 13103 tokens in (12928 cached), 230 out, $0.00020, status 200, stop

```json
{"finding": "Deployment-state evidence: ts-avatar-service and ts-preserve-service have no CPU or memory readings after 1777700212, indicating both were gone from that time onward. No other service shows missing readings, and no restart/readiness evidence is present. This does not explain the ts-ui-dashboard symptom: the slow call is ts-ui-dashboard -> ts-admin-basic-info-service (90% 0.0104 s before, 1.68 s after), and ts-admin-basic-info-service itself remains running (cpu 0.02081 -> 0.01392, mem 5.026e+08 -> 5.098e+08) with its own latency-90 rising 0.01024 -> 1.682 s, while all its downstream calls stayed fast. ts-avatar-service and ts-preserve-service are not called anywhere in the evidence, so their disappearance is likely incidental; the fault is at ts-admin-basic-info-service itself or between ts-ui-dashboard and it, not a missing deployment of the downstream services.", "confidence": 0.7}
```

**security agent** at 03:42:11: 2.09 s, 13097 tokens in (12928 cached), 355 out, $0.00028, status 200, stop

```json
{"type": "json_object", "finding": "No authentication, permission, or credential anomaly is evident. ts-auth-service remained healthy (0.0% failing before and after; latency-90 0.07796 s before vs 0.07637 s after; error mean 0 both periods) and its call to ts-verification-code-service stayed normal (0.0015 s before vs 0.00123 s after). Calls to ts-user-service and ts-user-service -> ts-auth-service also stayed normal (0.0781 s before vs 0.0777 s after). The ts-verification-code-service WARNs about Cookie not found / Code not found were already present at high volume before the incident (2934 before vs 1697 after) and are not new. The only user-visible slow path is ts-ui-dashboard -> ts-admin-basic-info-service (90% 0.0104 s before vs 1.68 s after), matching ts-admin-basic-info-service_latency-90 (0.01024 s before vs 1.682 s after), while that service's own calls to ts-config-service, ts-contacts-service, ts-price-service, ts-station-service and ts-train-service all remained fast and 0.0% failing, and its CPU/memory readings continue. This points to latency inside ts-admin-basic-info-service or on the dashboard-to-service path, not to an auth, permission, or credential problem. The ts-admin-user-service log line showing a plaintext password in a user update log (at 1777700215) is a credential-handling hygiene concern but is unrelated to the observed slowdown.", "confidence": 0.7}
```

**logs agent** at 03:42:11: 2.54 s, 13102 tokens in (12928 cached), 526 out, $0.00038, status 200, stop

```json
{"finding": "The only clear latency anomaly in the logs/metrics is on ts-admin-basic-info-service: its own latency-90 went from mean 0.01024 s before 1777700212 to 1.682 s after, and the caller ts-ui-dashboard -> ts-admin-basic-info-service call went from 90% within 0.0104 s before to 1.68 s after (0.0% failing both). This matches the user-reported symptom (90% within 0.0112 s before, 1.68 s after). All of ts-admin-basic-info-service's downstream calls (to ts-config-service, ts-contacts-service, ts-price-service, ts-station-service, ts-train-service) stayed fast and 0.0% failing, and those downstream services' own metrics (e.g., ts-contacts-service latency-90 0.006646 -> 0.006034, ts-config-service 0.004981 -> 0.004732, ts-price-service 0.006381 -> 0.006055, ts-station-service 0.003806 -> 0.003035, ts-train-service 0.002818 -> 0.002537) show no degradation, so the fault appears to be in ts-admin-basic-info-service itself rather than in its dependencies. Note also that ts-avatar-service and ts-preserve-service have no CPU or memory readings after 1777700212 (gone from then on), ts-seat-service workload drops to 0 after, ts-train-food-service and ts-food-service workloads drop to 0, and several calls (ts-basic-service -> ts-price-service 17 before/none after, ts-seat-service -> ts-config-service 38 before/none after, ts-seat-service -> ts-order-other-service 38 before/none after, ts-train-food-service -> mysql 11 before/none after, ts-travel2-service -> ts-seat-service 25 before/none after, ts-food-service -> ts-train-food-service 15 before/none after) stop after the onset; these look like traffic/route changes rather than the 1.68 s latency source. Log counts across most services simply decrease roughly proportionally after 1777700212, with no error spike (e.g., ts-route-service 'Route not found' 540->479 and 545->395, ts-admin-route-service 'Get status error' 41->14).", "confidence": 0.7}
```

**monitoring agent** at 03:42:11: 2.87 s, 13103 tokens in (12928 cached), 576 out, $0.00041, status 200, stop

```json
{"finding": "The only clear performance regression is at ts-admin-basic-info-service: its own metric latency-90 jumps from mean 0.01024 s in the 5min before 1777700212 to 1.682 s after, while CPU (0.02081 -> 0.01392), memory (5.026e+08 -> 5.098e+08), error (0 in both), workload (0.5532 -> 0.4382) and latency-50 (0.007399 -> 0.006362) stay normal. Its downstream calls all remain fast and 0.0% failing: ts-config-service 0.00665 -> 0.00478 s, ts-contacts-service 0.00876 -> 0.00608 s, ts-price-service 0.0066 -> 0.00631 s, ts-station-service 0.00485 -> 0.00404 s, ts-train-service 0.0034 -> 0.00331 s. ts-ui-dashboard's call to ts-admin-basic-info-service mirrors the symptom exactly (0.0% failing before and after; latency-90 0.0104 s before -> 1.68 s after), and all other ts-ui-dashboard calls stay fast (e.g. ts-admin-order-service 0.0162 -> 0.0143 s, ts-admin-route-service 0.0164 -> 0.0163 s, ts-admin-travel-service 0.071 -> 0.0551 s, ts-admin-user-service 0.0892 -> 0.0864 s). Because the caller-side call to ts-admin-basic-info-service is slow while every service it calls is fast and healthy, the fault is inside ts-admin-basic-info-service (or on the ts-ui-dashboard -> ts-admin-basic-info-service hop), not in its dependencies. No error counters rose anywhere (all error means 0 before and after). Also noted: ts-avatar-service and ts-preserve-service have no CPU or memory readings after 1777700212 (gone from then on), and several low-volume calls drop to zero after 1777700212 (e.g. ts-basic-service -> ts-price-service 17 before none after, ts-seat-service -> ts-config-service 38 before none after, ts-seat-service -> ts-order-other-service 38 before none after, ts-train-food-service -> mysql 11 before none after, ts-food-service -> ts-train-food-service 15 before none after, ts-travel2-service -> ts-seat-service 25 before none after); these are consistent with reduced traffic and do not show elevated errors or latency.", "confidence": 0.85}
```

**topology agent** at 03:42:11: 2.91 s, 13789 tokens in (13568 cached), 501 out, $0.00037, status 200, stop

```json
{"finding": "The only user-visible latency regression is on the call [ts-ui-dashboard -> ts-admin-basic-info-service]: 0.0% failing before and after, but 90th percentile went from 0.0104 s to 1.68 s. That matches the complaint exactly. The callee's own metric confirms it: ts-admin-basic-info-service_latency-90 is 0.01024 before and 1.682 after, while its latency-50 is essentially unchanged (0.007399 -> 0.006362), its error rate is 0 after, its CPU/mem are normal, and all five of its downstream calls (ts-config-service, ts-contacts-service, ts-price-service, ts-station-service, ts-train-service) are 0.0% failing and slightly faster after (e.g. ts-contacts-service 0.00876 -> 0.00608 s). So the slow leg is ts-admin-basic-info-service itself or the ts-ui-dashboard->ts-admin-basic-info-service path, not any downstream dependency and not ts-ui-dashboard overall (its other outbound calls, including ts-admin-order-service 0.0162 -> 0.0143 s and ts-admin-travel-service 0.071 -> 0.0551 s, are unchanged or faster). Supporting log evidence: ts-admin-basic-info-service logged its first modifyContacts line at 1777700262, and ts-contacts-service logged the matching successful response at 1777700262, i.e. the service was working but the request took long. Services ts-avatar-service and ts-preserve-service have no CPU/memory readings after 1777700212 (they were gone) but neither appears in the dependency graph of ts-ui-dashboard or ts-admin-basic-info-service, so their disappearance does not explain this symptom. Other zero-traffic links after the incident (ts-basic-service->ts-price-service, ts-seat-service->ts-config-service/ts-order-other-service, ts-food-service->ts-train-food-service, ts-travel2-service->ts-seat-service, ts-travel-plan-service->ts-seat-service/ts-train-service, ts-ui-dashboard->ts-contacts-service/ts-food-service) are on routes unrelated to the degraded call and their callees' own latencies stayed normal.", "confidence": 0.86}
```

**main agent** at 03:42:14: 2.16 s, 3065 tokens in (384 cached), 575 out, $0.00075, status 200, stop

```json
{"title": "ts-admin-basic-info-service latency regression slowed ts-ui-dashboard requests", "summary": "Starting around 1777700212, requests from ts-ui-dashboard to ts-admin-basic-info-service slowed dramatically: the 90th percentile rose from about 0.0104 s to 1.68 s, while error rates stayed at 0.0%. The slowdown originated inside ts-admin-basic-info-service, whose own latency-90 jumped from 0.01024 s to 1.682 s even though all of its downstream dependencies remained fast and healthy.", "cause": "ts-admin-basic-info-service itself became slow (code_slow) rather than any dependency or network path. Its own metric ts-admin-basic-info-service_latency-90 rose from mean 0.01024 s before 1777700212 to 1.682 s after, while its latency-50 stayed essentially unchanged (0.007399 -> 0.006362), error mean remained 0, CPU (0.02081 -> 0.01392) and memory (5.026e+08 -> 5.098e+08) stayed normal, and workload was not elevated (0.5532 -> 0.4382). All of its downstream calls stayed fast and 0.0% failing: ts-config-service 0.00665 -> 0.00478 s, ts-contacts-service 0.00876 -> 0.00608 s, ts-price-service 0.0066 -> 0.00631 s, ts-station-service 0.00485 -> 0.00404 s, ts-train-service 0.0034 -> 0.00331 s. The caller-side measurement mirrors the symptom exactly: ts-ui-dashboard -> ts-admin-basic-info-service latency-90 went 0.0104 s -> 1.68 s with 0.0% failing, matching the user-reported 90% within 0.0112 s before vs 1.68 s after. Logs confirm the service was alive and working but slow: ts-admin-basic-info-service logged its first modifyContacts line at 1777700262 and ts-contacts-service logged the matching successful response at 1777700262. The disappearance of ts-avatar-service and ts-preserve-service (no CPU or memory readings after 1777700212) is incidental, as neither appears in the dependency path of ts-ui-dashboard or ts-admin-basic-info-service.", "root_causes": [{"service": "ts-admin-basic-info-service", "fault_type": "code_slow"}], "propagation": [{"from": "ts-admin-basic-info-service", "to": "ts-ui-dashboard"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | Starting about 1777700212, users of ts-ui-dashboard saw page requests degrade | it makes no statement the records cover |
| not_enough_evidence | The 90th-percentile latency on the call from ts-ui-dashboard to ts-admin-basic-info-service rose from 0.0104 s to 1.68 s with no request failures | ts-ui-dashboard -> ts-admin-basic-info-service: time went from 0.0104 to 1.68; not checked: no |
| not_enough_evidence | ts-admin-basic-info-service's own latency-90 metric rose from 0.01024 s to 1.682 s | ts-admin-basic-info-service latency-90 went from 0.01024 to 1.682; not checked: s |
| not_enough_evidence | ts-admin-basic-info-service's p50 latency stayed around 0.0064 s | ts-admin-basic-info-service latency-50 went from 0.007399 to 0.006362; not checked: s stayed |
| not_enough_evidence | All downstream dependencies of ts-admin-basic-info-service stayed fast and error-free | it is about something the records do not cover |
| not_enough_evidence | The latency delay originates inside ts-admin-basic-info-service itself | it states no change or value to check |
| not_enough_evidence | ts-avatar-service and ts-preserve-service dropped out of CPU/memory telemetry after 1777700212 | no cpu measurement for the service named |
| not_enough_evidence | The telemetry dropout of ts-avatar-service and ts-preserve-service is not on the slow path and does not explain the latency symptom | it states no change or value to check |
| not_enough_evidence | ts-admin-basic-info-service has a slow-handler fault in its own code | it makes no statement the records cover |
| not_enough_evidence | ts-admin-basic-info-service's self-measured latency-90 went from 0.01024 s before to 1.682 s after 1777700212 | it states no change or value to check |
| not_enough_evidence | The caller ts-ui-dashboard -> ts-admin-basic-info-service measured 0.0104 s -> 1.68 s with 0.0% failing on both sides | ts-ui-dashboard -> ts-admin-basic-info-service: time went from 0.0104 to 1.68; share went from 0 to 0; not checked: caller both sides |
| not_enough_evidence | ts-admin-basic-info-service's latency-50 stayed approximately 0.0074 -> 0.0064 s | ts-admin-basic-info-service latency-50 went from 0.007399 to 0.006362; not checked: s stayed |
| not_enough_evidence | ts-admin-basic-info-service's error rate remained 0 | ts-admin-basic-info-service error went from 0 to 0; not checked: s remained |
| supported | ts-admin-basic-info-service's downstream call to ts-config-service went from 0.00665 s to 0.00478 s | ts-admin-basic-info-service -> ts-config-service: time went from 0.00665 to 0.00478 |
| supported | ts-admin-basic-info-service's downstream call to ts-contacts-service went from 0.00876 s to 0.00608 s | ts-admin-basic-info-service -> ts-contacts-service: time went from 0.00876 to 0.00608 |
| supported | ts-admin-basic-info-service's downstream call to ts-price-service went from 0.0066 s to 0.00631 s | ts-admin-basic-info-service -> ts-price-service: time went from 0.0066 to 0.00631 |
| supported | ts-admin-basic-info-service's downstream call to ts-station-service went from 0.00485 s to 0.00404 s | ts-admin-basic-info-service -> ts-station-service: time went from 0.00485 to 0.00404 |
| supported | ts-admin-basic-info-service's downstream call to ts-train-service went from 0.0034 s to 0.00331 s | ts-admin-basic-info-service -> ts-train-service: time went from 0.0034 to 0.00331 |
| not_enough_evidence | The callees' own metrics were unchanged, including ts-config-service latency-90 0.00498 -> 0.00473 s, ts-price-service 0.00638 -> 0.00606 s, ts-station-service 0.00381 -> 0.00304 s, and ts-train-service 0.00282 -> 0.00254 s | ts-config-service latency-90 went from 0.004981 to 0.004732; not checked: callees' including 0 00638 0 00606 |
| not_enough_evidence | ts-admin-basic-info-service's CPU dropped from 0.0208 to 0.0139 | ts-admin-basic-info-service cpu went from 0.02081 to 0.01392; not checked: s |
| not_enough_evidence | ts-admin-basic-info-service's workload fell from 0.5532 to 0.4382 | ts-admin-basic-info-service workload went from 0.5532 to 0.4382; not checked: s |
| not_enough_evidence | There were no new errors, restarts, or memory pressure on ts-admin-basic-info-service | ts-admin-basic-info-service mem changed 1.01x, so it did not rise; not checked: new restarts or |
| not_enough_evidence | The evidence rules out cpu_stress, memory_stress, service_down, and downstream dependency faults | it states no change or value to check |
| not_enough_evidence | The p50-unchanged and p90-collapsed pattern points to a subset of requests being held back in ts-admin-basic-info-service's own code | it states no change or value to check |
| not_enough_evidence | ts-avatar-service and ts-preserve-service had no CPU or memory readings after 1777700212 | it states no change or value to check |
| not_enough_evidence | Zero-traffic edges stopped after 1777700212, including ts-basic-service -> ts-price-service, ts-seat-service -> ts-config-service/ts-order-other-service, ts-travel-plan-service -> ts-seat-service/ts-train-service, ts-travel2-service -> ts-seat-service, ts-food-service -> ts-train-food-service, ts-train-food-service -> mysql, and ts-ui-dashboard -> ts-contacts-service/ts-food-service | it names several calls |
| not_enough_evidence | The disappearance of ts-avatar-service and ts-preserve-service and the stopped zero-traffic edges are consistent with reduced traffic, not with the latency regression | a negated number cannot be checked |
