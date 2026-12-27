# orca-cd4a7473, raw

- System: ts
- True cause: ts-preserve-service (request_altered), ts-security-service (request_altered)
- Cost: $0.0190 for 21 calls, 33.9 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | ts-preserve-service (request_altered) | yes | yes |
| 2 | ts-preserve-service (request_altered) | yes | yes |
| 3 | ts-preserve-service (request_altered) | yes | yes |

## What users noticed

Users report slow or failing requests on ts-ui-dashboard. Page 1: 0.0% failing before, 80.2% after; 90% finished within 0.584 s before, 4.37 s after. Page 2: 5 requests before, none after. Page 3: 5 requests before, none after

## Evidence shown (314 lines)

```text
log [ts-assurance-service] INFO [getAllAssuranceType][Get Assurance Type] (similar lines: 131 before, 21 after) (at 1757180559)
log [ts-auth-service] INFO Login request of username: fdse_microservice (similar lines: 1005 before, 174 after) (at 1757180556)
log [ts-basic-service] INFO [queryForTravel][Query for travel][Travel: Travel(trip=Trip(id=<ID>, tripId=Z1236, trainTypeName=ZhiDa, routeId=<ID>, startStationName=shanghai, stationsName=nanjing, terminalStationName=beijing, startTime=2013-05-04 7:05:52, endTime=2013-05-04 12:51:52), startPlace=taiyuan, endPlace=shanghai, depar (similar lines: 5 before, 3 after) (at 1757180587)
log [ts-config-service] INFO [retrieve][Retrieve config][configName: DirectTicketAllocationProportion] (similar lines: 2438 before, 450 after) (at 1757180557)
log [ts-consign-service] INFO [findByAccountId][Find consign by account id][id: <ID>] (similar lines: 75 before, 9 after) (at 1757180588)
log [ts-contacts-service] INFO [findContactsByAccountId][Find Contacts By Account Id][accountId: <ID>] (similar lines: 366 before, 68 after) (at 1757180557)
log [ts-delivery-service] INFO Restarting Consumer@68608ea: tags=[[]], channel=null, acknowledgeMode=AUTO local queue size=0 (similar lines: 0 before, 1 after) (at 1757180578)
log [ts-delivery-service] ERROR Failed to check/redeclare auto-delete queue(s). (similar lines: 48 before, 48 after) (at 1757180558)
log [ts-food-service] INFO [getAllFood][get All Food with info][data:2025-09-06 start:shanghai end:taiyuan tripid:Z1234] (similar lines: 34 before, 10 after) (at 1757180605)
log [ts-food-service] ERROR [getAllFood][Get the Get Food Request Failed!][foodStoresListResult is null][date: 2025-09-06, tripId: G1236] (similar lines: 17 before, 3 after) (at 1757180585)
log [ts-food-service] ERROR [getAllFood][reGetTrainFoodListResult][Get the Get Food Request Failed!][date: 2025-09-06, tripId: Z1236] (similar lines: 218 before, 44 after) (at 1757180557)
log [ts-notification-service] INFO Restarting Consumer@be80a93: tags=[[]], channel=null, acknowledgeMode=AUTO local queue size=0 (similar lines: 0 before, 1 after) (at 1757180580)
log [ts-notification-service] ERROR Failed to check/redeclare auto-delete queue(s). (similar lines: 48 before, 48 after) (at 1757180560)
log [ts-order-other-service] WARN [getSoldTickets][Seat][No content][seat from date: 2025-09-27, train number: T1235 (similar lines: 200 before, 50 after) (at 1757180557)
log [ts-order-other-service] WARN [getSoldTickets][Seat][No content][seat from date: 2025-10-04, train number: Z1236 (similar lines: 702 before, 158 after) (at 1757180557)
log [ts-order-other-service] INFO [getSoldTickets][Get Sold Ticket][Travel Date: 2025-09-27] (similar lines: 986 before, 218 after) (at 1757180557)
log [ts-order-other-service] WARN [getSoldTickets][Seat][No content][seat from date: 2025-09-08, train number: K1345 (similar lines: 84 before, 10 after) (at 1757180580)
log [ts-order-service] INFO [getSoldTickets][Left ticket info][info is: LeftTicketInfo{soldTickets=[Ticket(seatNo=1095443963, startStation=suzhou, destStation=shanghai)]}] (similar lines: 27 before, 6 after) (at 1757180559)
log [ts-order-service] WARN [getSoldTickets][Seat][Left ticket info is empty][seat from date: 2025-10-02, train number: G1236] (similar lines: 483 before, 54 after) (at 1757180610)
log [ts-preserve-service] SEVERE Servlet.service() for servlet [dispatcherServlet] in context with path [] threw exception [Request processing failed; nested exception is org.springframework.web.client.HttpClientErrorException$NotFound: 404 Not Found: [{"timestamp":"2025-09-06T17:42:39.347+00:00","status":404,"error":"Not Found","m (similar lines: 0 before, 1603 after) (at 1757180559)
log [ts-preserve-service] INFO [preserve][Preserve Account order][from suzhou to shanghai at 2025-09-14] (similar lines: 9 before, 163 after) (at 1757180560)
log [ts-price-service] INFO [findByRouteIdAndTrainType][Query price][routeId and Train Type: [<ID>:TeKuai, <ID>:ZhiDa]] (similar lines: 57 before, 15 after) (at 1757180603)
log [ts-route-plan-service] INFO [getRouteByRouteId][Get Route By Id Success] (similar lines: 132 before, 32 after) (at 1757180557)
log [ts-route-service] INFO [getRouteByStartAndEnd][Query routes][start: shanghai, end: taiyuan] (similar lines: 59 before, 13 after) (at 1757180556)
log [ts-seat-service] INFO [getLeftTicketOfInterval][Get Order tickets result][result is <200,Response(status=1, msg=Success, data=LeftTicketInfo{soldTickets=[Ticket(seatNo=1095443963, startStation=suzhou, destStation=shanghai)]}),[vary:"Origin", "Access-Control-Request-Method", "Access-Control-Request-Headers", x-content-typ (similar lines: 6 before, 6 after) (at 1757180559)
log [ts-station-food-service] INFO [Food Map Service][Get FoodStores By StationNames] (similar lines: 148 before, 24 after) (at 1757180559)
log [ts-station-service] INFO [queryForIdBatch][Query stations for id batch][StationNameNumbers: 2] (similar lines: 530 before, 91 after) (at 1757180557)
log [ts-train-food-service] INFO [Food Map Service][Get TrainFoods By TripId] (similar lines: 366 before, 68 after) (at 1757180557)
log [ts-train-service] INFO [retrieveByNames][Retrieve train][TrainTypeNames: [TeKuai, ZhiDa, KuaiSu]] (similar lines: 266 before, 48 after) (at 1757180557)
log [ts-travel-plan-service] INFO [getRestTicketNumber][Seat Request][Seat Request is: Seat(travelDate=2025-09-16, trainNumber=Z1236, startStation=shanghai, destStation=taiyuan, seatType=2, totalNum=2147483647, stations=[taiyuan, shijiazhuang, nanjing, shanghai])] (similar lines: 34 before, 12 after) (at 1757180587)
log [ts-travel-service] INFO [getRouteByRouteId][Get Route By Id][Routes Response is : Response(status=1, msg=Success, data={id=<ID>, stations=[suzhou, shanghai], distances=[0, 50], startStation=suzhou, endStation=shanghai})] (similar lines: 16 before, 4 after) (at 1757180560)
log [ts-travel2-service] INFO [getTripAllDetailInfo][Get trip detail][TripId: T1235] (similar lines: 56 before, 14 after) (at 1757180556)
log [ts-user-service] INFO [getUserByUserId][Get user by user id][UserId: <ID>] (similar lines: 1049 before, 174 after) (at 1757180556)
log [ts-verification-code-service] INFO [verifyCode][receivedCode: 1BVQMF] (similar lines: 0 before, 1 after) (at 1757180558)
log [ts-verification-code-service] WARN [verifyCode][Get image code warn][Code not found][CookieId: 811B4A00A06E4AC2BCF9D58DD7019F2E] (similar lines: 2010 before, 348 after) (at 1757180556)
log [ts-verification-code-service] WARN [verifyCode][Verify code warn][Cookie not found][Path Info: null] (similar lines: 2010 before, 348 after) (at 1757180556)
metric mysql_cpu: mean 0.04443 in the 4min before 1757180556, 0.01139 in the 4min after
metric mysql_mem: mean 3.224e+08 in the 4min before 1757180556, 3.224e+08 in the 4min after
metric ts-admin-travel-service_cpu: mean 0.004938 in the 4min before 1757180556, 0.005626 in the 4min after
metric ts-auth-service_workload: mean 4.185 in the 4min before 1757180556, 0.7255 in the 4min after
metric ts-auth-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-auth-service_latency-50: mean 0.09092 in the 4min before 1757180556, 0.09328 in the 4min after
metric ts-auth-service_latency-90: mean 0.09744 in the 4min before 1757180556, 0.1118 in the 4min after
metric ts-basic-service_workload: mean 3.864 in the 4min before 1757180556, 0.5128 in the 4min after
metric ts-basic-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-basic-service_latency-50: mean 0.0373 in the 4min before 1757180556, 0.0394 in the 4min after
metric ts-basic-service_latency-90: mean 0.04965 in the 4min before 1757180556, 0.06903 in the 4min after
metric ts-cancel-service_workload: mean 0.04164 in the 4min before 1757180556, 0 in the 4min after
metric ts-config-service_workload: mean 10.15 in the 4min before 1757180556, 1.876 in the 4min after
metric ts-admin-travel-service_mem: mean 6.704e+08 in the 4min before 1757180556, 6.707e+08 in the 4min after
metric ts-config-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-config-service_latency-50: mean 0.003236 in the 4min before 1757180556, 0.00334 in the 4min after
metric ts-config-service_latency-90: mean 0.004336 in the 4min before 1757180556, 0.004491 in the 4min after
metric ts-consign-price-service_workload: mean 0.05413 in the 4min before 1757180556, 0 in the 4min after
metric ts-consign-service_workload: mean 0.4747 in the 4min before 1757180556, 0.03753 in the 4min after
metric ts-consign-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-consign-service_latency-50: mean 0.009562 in the 4min before 1757180556, 0.01159 in the 4min after
metric ts-consign-service_latency-90: mean 0.03567 in the 4min before 1757180556, 0.01165 in the 4min after
metric ts-contacts-service_workload: mean 2.078 in the 4min before 1757180556, 0.2835 in the 4min after
metric ts-contacts-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-admin-user-service_cpu: mean 0.005744 in the 4min before 1757180556, 0.005477 in the 4min after
metric ts-contacts-service_latency-50: mean 0.005585 in the 4min before 1757180556, 0.004774 in the 4min after
metric ts-contacts-service_latency-90: mean 0.008131 in the 4min before 1757180556, 0.006523 in the 4min after
metric ts-food-service_workload: mean 1.686 in the 4min before 1757180556, 0.2835 in the 4min after
metric ts-food-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-food-service_latency-50: mean 0.01335 in the 4min before 1757180556, 0.01515 in the 4min after
metric ts-food-service_latency-90: mean 0.04933 in the 4min before 1757180556, 0.05608 in the 4min after
metric ts-inside-payment-service_workload: mean 0.179 in the 4min before 1757180556, 0 in the 4min after
metric ts-order-other-service_workload: mean 6.517 in the 4min before 1757180556, 1.259 in the 4min after
metric ts-order-other-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-order-other-service_latency-50: mean 0.003837 in the 4min before 1757180556, 0.003693 in the 4min after
metric ts-admin-user-service_mem: mean 6.663e+08 in the 4min before 1757180556, 6.662e+08 in the 4min after
metric ts-order-other-service_latency-90: mean 0.005396 in the 4min before 1757180556, 0.005302 in the 4min after
metric ts-order-service_workload: mean 9.931 in the 4min before 1757180556, 1.313 in the 4min after
metric ts-order-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-order-service_latency-50: mean 0.003629 in the 4min before 1757180556, 0.003744 in the 4min after
metric ts-order-service_latency-90: mean 0.00583 in the 4min before 1757180556, 0.005858 in the 4min after
metric ts-payment-service_workload: mean 0.1332 in the 4min before 1757180556, 0 in the 4min after
metric ts-preserve-service_workload: mean 0.5455 in the 4min before 1757180556, 6.684 in the 4min after
metric ts-preserve-service_error: mean 0 in the 4min before 1757180556, 1 in the 4min after
metric ts-preserve-service_latency-50: mean 0.2397 in the 4min before 1757180556, 0.01079 in the 4min after
metric ts-preserve-service_latency-90: mean 0.5821 in the 4min before 1757180556, 0.01701 in the 4min after
metric ts-assurance-service_cpu: mean 0.03207 in the 4min before 1757180556, 0.00792 in the 4min after
metric ts-price-service_workload: mean 3.06 in the 4min before 1757180556, 0.3919 in the 4min after
metric ts-price-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-price-service_latency-50: mean 0.00384 in the 4min before 1757180556, 0.003744 in the 4min after
metric ts-price-service_latency-90: mean 0.004882 in the 4min before 1757180556, 0.004786 in the 4min after
metric ts-route-plan-service_workload: mean 0.6912 in the 4min before 1757180556, 0.1418 in the 4min after
metric ts-route-plan-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-route-plan-service_latency-50: mean 0.2658 in the 4min before 1757180556, 0.3563 in the 4min after
metric ts-route-plan-service_latency-90: mean 0.6438 in the 4min before 1757180556, 0.5259 in the 4min after
metric ts-route-service_workload: mean 8.257 in the 4min before 1757180556, 1.363 in the 4min after
metric ts-route-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-assurance-service_mem: mean 7.831e+08 in the 4min before 1757180556, 7.89e+08 in the 4min after
metric ts-route-service_latency-50: mean 0.006731 in the 4min before 1757180556, 0.006738 in the 4min after
metric ts-route-service_latency-90: mean 0.01208 in the 4min before 1757180556, 0.01286 in the 4min after
metric ts-seat-service_workload: mean 10.71 in the 4min before 1757180556, 1.876 in the 4min after
metric ts-seat-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-seat-service_latency-50: mean 0.01597 in the 4min before 1757180556, 0.01664 in the 4min after
metric ts-seat-service_latency-90: mean 0.02155 in the 4min before 1757180556, 0.04151 in the 4min after
metric ts-security-service_workload: mean 0.5455 in the 4min before 1757180556, 6.684 in the 4min after
metric ts-security-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-security-service_latency-50: mean 0.02408 in the 4min before 1757180556, 0.002711 in the 4min after
metric ts-security-service_latency-90: mean 0.06211 in the 4min before 1757180556, 0.004235 in the 4min after
metric ts-auth-service_cpu: mean 0.4941 in the 4min before 1757180556, 0.09648 in the 4min after
metric ts-station-food-service_workload: mean 0.6163 in the 4min before 1757180556, 0.1001 in the 4min after
metric ts-station-food-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-station-food-service_latency-50: mean 0.008615 in the 4min before 1757180556, 0.0076 in the 4min after
metric ts-station-food-service_latency-90: mean 0.01314 in the 4min before 1757180556, 0.01147 in the 4min after
metric ts-station-service_workload: mean 5.521 in the 4min before 1757180556, 0.6463 in the 4min after
metric ts-station-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-station-service_latency-50: mean 0.003334 in the 4min before 1757180556, 0.003466 in the 4min after
metric ts-station-service_latency-90: mean 0.004391 in the 4min before 1757180556, 0.004241 in the 4min after
metric ts-train-food-service_workload: mean 1.524 in the 4min before 1757180556, 0.2835 in the 4min after
metric ts-train-food-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-auth-service_mem: mean 8.251e+08 in the 4min before 1757180556, 8.29e+08 in the 4min after
metric ts-train-food-service_latency-50: mean 0.004769 in the 4min before 1757180556, 0.00439 in the 4min after
metric ts-train-food-service_latency-90: mean 0.006677 in the 4min before 1757180556, 0.005807 in the 4min after
metric ts-train-service_workload: mean 6.704 in the 4min before 1757180556, 1.067 in the 4min after
metric ts-train-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-train-service_latency-50: mean 0.003733 in the 4min before 1757180556, 0.003614 in the 4min after
metric ts-train-service_latency-90: mean 0.005604 in the 4min before 1757180556, 0.005249 in the 4min after
metric ts-travel-plan-service_workload: mean 0.6912 in the 4min before 1757180556, 0.1418 in the 4min after
metric ts-travel-plan-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-travel-plan-service_latency-50: mean 0.4244 in the 4min before 1757180556, 0.5283 in the 4min after
metric ts-travel-plan-service_latency-90: mean 1.014 in the 4min before 1757180556, 1.301 in the 4min after
metric ts-avatar-service_cpu: mean 0.008766 in the 4min before 1757180556, 0.009757 in the 4min after
metric ts-travel-service_workload: mean 3.339 in the 4min before 1757180556, 0.5212 in the 4min after
metric ts-travel-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-travel-service_latency-50: mean 0.04395 in the 4min before 1757180556, 0.03045 in the 4min after
metric ts-travel-service_latency-90: mean 0.2171 in the 4min before 1757180556, 0.1848 in the 4min after
metric ts-travel2-service_workload: mean 2.053 in the 4min before 1757180556, 0.417 in the 4min after
metric ts-travel2-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-travel2-service_latency-50: mean 0.08657 in the 4min before 1757180556, 0.08729 in the 4min after
metric ts-travel2-service_latency-90: mean 0.1526 in the 4min before 1757180556, 0.2462 in the 4min after
metric ts-ui-dashboard_workload: mean 26.42 in the 4min before 1757180556, 4.92 in the 4min after
metric ts-ui-dashboard_error: mean 0 in the 4min before 1757180556, 0.07542 in the 4min after
metric ts-avatar-service_mem: mean 2.072e+08 in the 4min before 1757180556, 2.078e+08 in the 4min after
metric ts-ui-dashboard_latency-50: mean 0.008085 in the 4min before 1757180556, 0.01008 in the 4min after
metric ts-ui-dashboard_latency-90: mean 0.09959 in the 4min before 1757180556, 0.7908 in the 4min after
metric ts-user-service_workload: mean 4.368 in the 4min before 1757180556, 0.7255 in the 4min after
metric ts-user-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-user-service_latency-50: mean 0.004041 in the 4min before 1757180556, 0.004022 in the 4min after
metric ts-user-service_latency-90: mean 0.005277 in the 4min before 1757180556, 0.005393 in the 4min after
metric ts-verification-code-service_workload: mean 8.369 in the 4min before 1757180556, 1.451 in the 4min after
metric ts-verification-code-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-verification-code-service_latency-50: mean 0.002473 in the 4min before 1757180556, 0.002602 in the 4min after
metric ts-verification-code-service_latency-90: mean 0.003222 in the 4min before 1757180556, 0.003453 in the 4min after
metric rabbitmq_cpu: mean 0.01051 in the 4min before 1757180556, 0.01046 in the 4min after
metric ts-basic-service_cpu: mean 0.2399 in the 4min before 1757180556, 0.07717 in the 4min after
metric ts-basic-service_mem: mean 7.464e+08 in the 4min before 1757180556, 7.588e+08 in the 4min after
metric ts-cancel-service_cpu: mean 0.007041 in the 4min before 1757180556, 0.006308 in the 4min after
metric ts-cancel-service_mem: mean 6.893e+08 in the 4min before 1757180556, 6.903e+08 in the 4min after
metric ts-config-service_cpu: mean 0.08495 in the 4min before 1757180556, 0.01446 in the 4min after
metric ts-config-service_mem: mean 8.099e+08 in the 4min before 1757180556, 8.108e+08 in the 4min after
metric ts-consign-price-service_cpu: mean 0.006751 in the 4min before 1757180556, 0.005545 in the 4min after
metric ts-consign-price-service_mem: mean 7.97e+08 in the 4min before 1757180556, 7.983e+08 in the 4min after
metric ts-consign-service_cpu: mean 0.03013 in the 4min before 1757180556, 0.008531 in the 4min after
metric ts-consign-service_mem: mean 8.122e+08 in the 4min before 1757180556, 8.137e+08 in the 4min after
metric rabbitmq_mem: mean 2.088e+08 in the 4min before 1757180556, 2.089e+08 in the 4min after
metric ts-contacts-service_cpu: mean 0.06278 in the 4min before 1757180556, 0.00882 in the 4min after
metric ts-contacts-service_mem: mean 8.02e+08 in the 4min before 1757180556, 8.061e+08 in the 4min after
metric ts-delivery-service_cpu: mean 0.00778 in the 4min before 1757180556, 0.007337 in the 4min after
metric ts-delivery-service_mem: mean 7.517e+08 in the 4min before 1757180556, 7.526e+08 in the 4min after
metric ts-execute-service_cpu: mean 0.005148 in the 4min before 1757180556, 0.005323 in the 4min after
metric ts-execute-service_mem: mean 7.232e+08 in the 4min before 1757180556, 7.231e+08 in the 4min after
metric ts-food-delivery-service_cpu: mean 0.006068 in the 4min before 1757180556, 0.005581 in the 4min after
metric ts-food-delivery-service_mem: mean 7.579e+08 in the 4min before 1757180556, 7.578e+08 in the 4min after
metric ts-food-service_cpu: mean 0.06593 in the 4min before 1757180556, 0.0201 in the 4min after
metric ts-food-service_mem: mean 8.266e+08 in the 4min before 1757180556, 8.347e+08 in the 4min after
metric ts-admin-basic-info-service_cpu: mean 0.005137 in the 4min before 1757180556, 0.005058 in the 4min after
metric ts-gateway-service_cpu: mean 0.004946 in the 4min before 1757180556, 0.005293 in the 4min after
metric ts-gateway-service_mem: mean 6.969e+08 in the 4min before 1757180556, 6.97e+08 in the 4min after
metric ts-inside-payment-service_cpu: mean 0.03601 in the 4min before 1757180556, 0.006374 in the 4min after
metric ts-inside-payment-service_mem: mean 7.816e+08 in the 4min before 1757180556, 7.863e+08 in the 4min after
metric ts-news-service_cpu: mean 7.275e-05 in the 4min before 1757180556, 8.507e-05 in the 4min after
metric ts-news-service_mem: mean 9.632e+06 in the 4min before 1757180556, 9.667e+06 in the 4min after
metric ts-notification-service_cpu: mean 0.007759 in the 4min before 1757180556, 0.007541 in the 4min after
metric ts-notification-service_mem: mean 7.602e+08 in the 4min before 1757180556, 7.609e+08 in the 4min after
metric ts-order-other-service_cpu: mean 0.07873 in the 4min before 1757180556, 0.02412 in the 4min after
metric ts-order-other-service_mem: mean 7.943e+08 in the 4min before 1757180556, 8.036e+08 in the 4min after
metric ts-admin-basic-info-service_mem: mean 6.912e+08 in the 4min before 1757180556, 6.91e+08 in the 4min after
metric ts-order-service_cpu: mean 0.152 in the 4min before 1757180556, 0.06399 in the 4min after
metric ts-order-service_mem: mean 8.169e+08 in the 4min before 1757180556, 8.202e+08 in the 4min after
metric ts-payment-service_cpu: mean 0.03508 in the 4min before 1757180556, 0.005559 in the 4min after
metric ts-payment-service_mem: mean 7.785e+08 in the 4min before 1757180556, 7.822e+08 in the 4min after
metric ts-preserve-other-service_cpu: mean 0.00543 in the 4min before 1757180556, 0.00559 in the 4min after
metric ts-preserve-other-service_mem: mean 6.881e+08 in the 4min before 1757180556, 6.88e+08 in the 4min after
metric ts-preserve-service_cpu: mean 0.09363 in the 4min before 1757180556, 0.4472 in the 4min after
metric ts-preserve-service_mem: mean 7.443e+08 in the 4min before 1757180556, 7.611e+08 in the 4min after
metric ts-price-service_cpu: mean 0.06408 in the 4min before 1757180556, 0.008321 in the 4min after
metric ts-price-service_mem: mean 8.053e+08 in the 4min before 1757180556, 8.158e+08 in the 4min after
metric ts-admin-order-service_cpu: mean 0.005665 in the 4min before 1757180556, 0.005639 in the 4min after
metric ts-rebook-service_cpu: mean 0.005048 in the 4min before 1757180556, 0.00581 in the 4min after
metric ts-rebook-service_mem: mean 6.68e+08 in the 4min before 1757180556, 6.679e+08 in the 4min after
metric ts-route-plan-service_cpu: mean 0.08083 in the 4min before 1757180556, 0.03552 in the 4min after
metric ts-route-plan-service_mem: mean 7.166e+08 in the 4min before 1757180556, 7.196e+08 in the 4min after
metric ts-route-service_cpu: mean 0.1531 in the 4min before 1757180556, 0.05525 in the 4min after
metric ts-route-service_mem: mean 8.207e+08 in the 4min before 1757180556, 8.316e+08 in the 4min after
metric ts-seat-service_cpu: mean 0.3128 in the 4min before 1757180556, 0.1131 in the 4min after
metric ts-seat-service_mem: mean 7.429e+08 in the 4min before 1757180556, 7.469e+08 in the 4min after
metric ts-security-service_cpu: mean 0.08053 in the 4min before 1757180556, 0.1468 in the 4min after
metric ts-security-service_mem: mean 7.765e+08 in the 4min before 1757180556, 8.065e+08 in the 4min after
metric ts-admin-order-service_mem: mean 6.658e+08 in the 4min before 1757180556, 6.657e+08 in the 4min after
metric ts-station-food-service_cpu: mean 0.02866 in the 4min before 1757180556, 0.008105 in the 4min after
metric ts-station-food-service_mem: mean 7.833e+08 in the 4min before 1757180556, 7.882e+08 in the 4min after
metric ts-station-service_cpu: mean 0.06363 in the 4min before 1757180556, 0.01296 in the 4min after
metric ts-station-service_mem: mean 8.182e+08 in the 4min before 1757180556, 8.273e+08 in the 4min after
metric ts-ticket-office-service_cpu: mean 3.883e-06 in the 4min before 1757180556, 3.526e-06 in the 4min after
metric ts-ticket-office-service_mem: mean 9.182e+07 in the 4min before 1757180556, 9.183e+07 in the 4min after
metric ts-train-food-service_cpu: mean 0.03334 in the 4min before 1757180556, 0.009724 in the 4min after
metric ts-train-food-service_mem: mean 7.883e+08 in the 4min before 1757180556, 7.962e+08 in the 4min after
metric ts-train-service_cpu: mean 0.08735 in the 4min before 1757180556, 0.01779 in the 4min after
metric ts-train-service_mem: mean 8.115e+08 in the 4min before 1757180556, 8.219e+08 in the 4min after
metric ts-admin-route-service_cpu: mean 0.005044 in the 4min before 1757180556, 0.00568 in the 4min after
metric ts-travel-plan-service_cpu: mean 0.1139 in the 4min before 1757180556, 0.02774 in the 4min after
metric ts-travel-plan-service_mem: mean 7.414e+08 in the 4min before 1757180556, 7.469e+08 in the 4min after
metric ts-travel-service_cpu: mean 0.2956 in the 4min before 1757180556, 0.03933 in the 4min after
metric ts-travel-service_mem: mean 8.304e+08 in the 4min before 1757180556, 8.475e+08 in the 4min after
metric ts-travel2-service_cpu: mean 0.1431 in the 4min before 1757180556, 0.02733 in the 4min after
metric ts-travel2-service_mem: mean 8.056e+08 in the 4min before 1757180556, 8.119e+08 in the 4min after
metric ts-ui-dashboard_cpu: mean 0.03635 in the 4min before 1757180556, 0.01048 in the 4min after
metric ts-ui-dashboard_mem: mean 3.419e+07 in the 4min before 1757180556, 3.45e+07 in the 4min after
metric ts-user-service_cpu: mean 0.06371 in the 4min before 1757180556, 0.05834 in the 4min after
metric ts-user-service_mem: mean 7.973e+08 in the 4min before 1757180556, 8.035e+08 in the 4min after
metric ts-admin-route-service_mem: mean 6.692e+08 in the 4min before 1757180556, 6.695e+08 in the 4min after
metric ts-verification-code-service_cpu: mean 0.08414 in the 4min before 1757180556, 0.02264 in the 4min after
metric ts-verification-code-service_mem: mean 7.561e+08 in the 4min before 1757180556, 7.651e+08 in the 4min after
metric ts-voucher-service_cpu: mean 0.0004427 in the 4min before 1757180556, 0.0004669 in the 4min after
metric ts-voucher-service_mem: mean 4.139e+07 in the 4min before 1757180556, 4.139e+07 in the 4min after
metric ts-wait-order-service_cpu: mean 0.005818 in the 4min before 1757180556, 0.005633 in the 4min after
metric ts-wait-order-service_mem: mean 7.467e+08 in the 4min before 1757180556, 7.466e+08 in the 4min after
metric ts-assurance-service_workload: mean 0.7079 in the 4min before 1757180556, 0.08756 in the 4min after
metric ts-assurance-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-assurance-service_latency-50: mean 0.005074 in the 4min before 1757180556, 0.003968 in the 4min after
metric ts-assurance-service_latency-90: mean 0.01214 in the 4min before 1757180556, 0.005891 in the 4min after
call [ts-assurance-service -> mysql] 117 requests before, none after
call [ts-auth-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000938 s before, 0.00102 s after
call [ts-auth-service -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.00598 s before, 0.0085 s after
call [ts-basic-service -> ts-price-service] 0.0% failing before, 0.0% after; 90% finished within 0.00843 s before, 0.00991 s after
call [ts-basic-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.012 s before, 0.0142 s after
call [ts-basic-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00815 s before, 0.0103 s after
call [ts-basic-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00804 s before, 0.00977 s after
call [ts-cancel-service -> ts-inside-payment-service] 5 requests before, none after
call [ts-cancel-service -> ts-order-service] 15 requests before, none after
call [ts-cancel-service -> ts-user-service] 5 requests before, none after
call [ts-config-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000882 s before, 0.000964 s after
call [ts-consign-price-service -> mysql] 13 requests before, none after
call [ts-consign-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00115 s before, 0.00118 s after
call [ts-consign-service -> ts-consign-price-service] 13 requests before, none after
call [ts-contacts-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000855 s before, 0.000856 s after
call [ts-food-service -> mysql] 117 requests before, none after
call [ts-food-service -> ts-station-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.0173 s before, 0.0169 s after
call [ts-food-service -> ts-train-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.00947 s before, 0.0106 s after
call [ts-food-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0308 s before, 0.0254 s after
call [ts-inside-payment-service -> mysql] 120 requests before, none after
call [ts-inside-payment-service -> ts-order-service] 74 requests before, none after
call [ts-inside-payment-service -> ts-payment-service] 32 requests before, none after
call [ts-order-other-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000898 s before, 0.000945 s after
call [ts-order-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00108 s before, 0.00113 s after
call [ts-payment-service -> mysql] 94 requests before, none after
call [ts-preserve-service -> ts-assurance-service] 39 requests before, none after
call [ts-preserve-service -> ts-basic-service] 133 requests before, none after
call [ts-preserve-service -> ts-contacts-service] 133 requests before, none after
call [ts-preserve-service -> ts-food-service] 39 requests before, none after
call [ts-preserve-service -> ts-order-service] 133 requests before, none after
call [ts-preserve-service -> ts-seat-service] 133 requests before, none after
call [ts-preserve-service -> ts-security-service] 0.0% failing before, 100.0% after; 90% finished within 0.0673 s before, 0.00859 s after
call [ts-preserve-service -> ts-travel-service] 133 requests before, none after
call [ts-preserve-service -> ts-user-service] 39 requests before, none after
call [ts-price-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000862 s before, 0.000847 s after
call [ts-route-plan-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0128 s before, 0.0134 s after
call [ts-route-plan-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.179 s before, 0.172 s after
call [ts-route-plan-service -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.146 s before, 0.208 s after
call [ts-route-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000453 s before, 0.000479 s after
call [ts-seat-service -> ts-config-service] 0.0% failing before, 0.0% after; 90% finished within 0.00677 s before, 0.00803 s after
call [ts-seat-service -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00848 s before, 0.0108 s after
call [ts-seat-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.009 s before, 0.0245 s after
call [ts-security-service -> mysql] 266 requests before, none after
call [ts-security-service -> ts-order-other-service] 133 requests before, none after
call [ts-security-service -> ts-order-service] 131 requests before, none after
call [ts-station-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000658 s before, 0.000617 s after
call [ts-station-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000893 s before, 0.000868 s after
call [ts-train-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000806 s before, 0.000794 s after
call [ts-train-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000892 s before, 0.000851 s after
call [ts-travel-plan-service -> ts-route-plan-service] 0.0% failing before, 0.0% after; 90% finished within 0.687 s before, 0.53 s after
call [ts-travel-plan-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.0277 s before, 0.0361 s after
call [ts-travel-plan-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00689 s before, 0.00933 s after
call [ts-travel-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000891 s before, 0.000898 s after
call [ts-travel-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0695 s before, 0.0686 s after
call [ts-travel-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0096 s before, 0.0122 s after
call [ts-travel-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.0356 s before, 0.0572 s after
call [ts-travel2-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000821 s before, 0.000857 s after
call [ts-travel2-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.059 s before, 0.0902 s after
call [ts-travel2-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00943 s before, 0.0103 s after
call [ts-travel2-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.0259 s before, 0.0553 s after
call [ts-ui-dashboard -> ts-assurance-service] 0.0% failing before, 0.0% after; 90% finished within 0.00873 s before, 0.00972 s after
call [ts-ui-dashboard -> ts-auth-service] 0.0% failing before, 0.0% after; 90% finished within 0.101 s before, 0.135 s after
call [ts-ui-dashboard -> ts-cancel-service] 10 requests before, none after
call [ts-ui-dashboard -> ts-consign-service] 0.0% failing before, 0.0% after; 90% finished within 0.0377 s before, 0.0167 s after
call [ts-ui-dashboard -> ts-contacts-service] 0.0% failing before, 0.0% after; 90% finished within 0.00996 s before, 0.00993 s after
call [ts-ui-dashboard -> ts-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.055 s before, 0.0581 s after
call [ts-ui-dashboard -> ts-inside-payment-service] 38 requests before, none after
call [ts-ui-dashboard -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00919 s before, 0.0132 s after
call [ts-ui-dashboard -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.0117 s before, 0.0274 s after
call [ts-ui-dashboard -> ts-preserve-service] 0.0% failing before, 80.2% after; 90% finished within 0.584 s before, 4.37 s after
call [ts-ui-dashboard -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0171 s before, 0.0178 s after
call [ts-ui-dashboard -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00952 s before, 0.0111 s after
call [ts-ui-dashboard -> ts-travel-plan-service] 0.0% failing before, 0.0% after; 90% finished within 1.02 s before, 1.3 s after
call [ts-ui-dashboard -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.362 s before, 0.357 s after
call [ts-ui-dashboard -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.299 s before, 0.272 s after
call [ts-ui-dashboard -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.00788 s before, 0.0088 s after
call [ts-ui-dashboard -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.00581 s before, 0.00616 s after
call [ts-user-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000939 s before, 0.000974 s after
```

## Try 1

**topology agent** at 03:39:44: 1.94 s, 14319 tokens in (0 cached), 338 out, $0.00235, status 200, stop

```json
{
  "finding": "Topology analysis: ts-ui-dashboard calls ts-preserve-service; that call changed from 0.0% failing and 90% within 0.584 s before to 80.2% failing and 4.37 s after. Within ts-preserve-service's downstream dependencies, the only changed call is ts-preserve-service -> ts-security-service: 0.0% failing before, 100.0% failing after, 90% within 0.0673 s before vs 0.00859 s after. All other calls from ts-preserve-service (to ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show 133 or 39 requests before and none after, so they cannot be evaluated after the fault. ts-security-service's own metrics show workload rising 0.5455 -> 6.684, error 0 -> 0, latency-50 0.02408 -> 0.002711, latency-90 0.06211 -> 0.004235, CPU 0.08053 -> 0.1468, memory 7.765e+08 -> 8.065e+08; its calls to mysql, ts-order-other-service, and ts-order-service show requests before and none after. Thus the evidence localizes the failure to the ts-preserve-service -> ts-security-service link (or ts-security-service's handling of those calls), not to any other downstream dependency.",
  "confidence": 0.8
}
```

**monitoring agent** at 03:39:44: 2.56 s, 13579 tokens in (0 cached), 441 out, $0.00230, status 200, stop

```json
{"type":"json_object","finding": "The failure is localized to the ts-ui-dashboard -> ts-preserve-service path: calls from ts-ui-dashboard to ts-preserve-service went from 0.0% failing to 80.2% failing, with p90 latency rising from 0.584 s to 4.37 s. ts-preserve-service itself shows a matching error signal (ts-preserve-service_error mean 1 after, 0 before) and its workload jumps from 0.5455 to 6.684, with CPU rising from 0.09363 to 0.4472. Its own downstream call to ts-security-service is 100.0% failing after (0.0% before), while ts-security-service's own readings stay healthy: error mean 0 both before and after, p90 latency actually improves (0.06211 s to 0.004235 s), workload rises from 0.5455 to 6.684, CPU 0.08053 to 0.1468, memory 7.765e+08 to 8.065e+08. ts-preserve-service logs show 1603 SEVERE dispatcherServlet HttpClientErrorException$NotFound 404 lines after (0 before). Other ts-preserve-service downstream calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show requests before and none after, and those services' own metrics are normal, so the fault sits at ts-preserve-service (or its calls to ts-security-service), not at ts-security-service. Most other services show a broad traffic drop after 1757180556 (e.g. ts-ui-dashboard workload 26.42 to 4.92, ts-seat-service 10.71 to 1.876, ts-order-service 9.931 to 1.313), consistent with the failing preserve path suppressing load; their latencies and error rates remain normal. No CPU or memory exhaustion is evident anywhere.", "confidence": 0.86}
```

**security agent** at 03:39:44: 2.56 s, 13573 tokens in (0 cached), 422 out, $0.00229, status 200, stop

```json
{"type":"json_object","finding": "No authentication, permission, or credential problem is evident. ts-auth-service shows 0.0% failing calls to mysql and to ts-verification-code-service both before and after (90% latency 0.000938 s -> 0.00102 s and 0.00598 s -> 0.0085 s), with zero error metrics and stable latency (latency-90 0.09744 s -> 0.1118 s). ts-ui-dashboard -> ts-auth-service is 0.0% failing, 90% within 0.101 s before and 0.135 s after. ts-verification-code-service has 0.0% failing and 0 error; its WARN lines for 'Code not found' and 'Cookie not found' are unchanged in volume (2010 before, 348 after each), i.e. proportional to the drop in overall workload, and its CPU/mem readings continue. Login logs of ts-auth-service fall from 1005 to 174 lines, consistent with the general traffic drop rather than credential rejection. ts-user-service -> mysql is 0.0% failing with 0 error, and ts-preserve-service -> ts-user-service shows 39 requests before, none after, with no failure percentage reported. Access control therefore appears intact; the failure signature is the 100.0% failing calls from ts-preserve-service to ts-security-service (0.0% before), which is a service-to-service availability issue rather than an authentication or credential fault. Note that ts-security-service's own workload rose from 0.5455 to 6.684 with 0 error and latency-90 improving from 0.06211 s to 0.004235 s, while its calls to mysql (266 before, none after), ts-order-other-service (133 before, none after) and ts-order-service (131 before, none after) stopped, so no authorization logic failure is visible in its metrics.", "confidence": 0.6}
```

**deployments agent** at 03:39:44: 2.6 s, 13579 tokens in (0 cached), 568 out, $0.00238, status 200, stop

```json
{"type":"json_object","finding": "Deployment/restart evidence points at ts-preserve-service as the epicenter: its workload jumps from 0.5455 to 6.684 requests/s after 1757180556, its error rate goes from 0 to 1, and its CPU rises from 0.09363 to 0.4472 (mem 7.443e+08 to 7.611e+08), while its own latency drops (latency-90 0.5821 s -> 0.01701 s) because it now fails fast. The caller ts-ui-dashboard -> ts-preserve-service is the only user-facing path with failures: 0.0% failing before, 80.2% after; 90% finished within 0.584 s before, 4.37 s after. The log evidence shows ts-preserve-service emitting 1603 SEVERE dispatcherServlet 404 Not Found exceptions after 1757180559 (0 before), i.e. a burst of calls to a non-existent endpoint, consistent with a bad deploy/version of that service. Its downstream call ts-preserve-service -> ts-security-service is 0.0% failing before, 100.0% after (90% within 0.0673 s before, 0.00859 s after), and all other ts-preserve-service downstream calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) drop from 133/39 requests to none after, matching the failure at the caller. ts-security-service itself looks healthy: its own workload rises from 0.5455 to 6.684 and latency-90 falls from 0.06211 s to 0.004235 s with 0 errors, and its calls to mysql/ts-order-service/ts-order-other-service show no failures, so the fault is between ts-preserve-service and ts-security-service, not in ts-security-service. Restart evidence elsewhere is unrelated noise: ts-delivery-service (Restarting Consumer at 1757180578, 0 before/1 after) and ts-notification-service (Restarting Consumer at 1757180580, 0 before/1 after) both keep steady CPU/mem readings before and after, and their 'Failed to check/redeclare auto-delete queue(s)' errors are 48 before and 48 after — unchanged. No service shows missing CPU/memory readings after the incident start, so no service disappeared; the only service with a clear state change consistent with a redeploy is ts-preserve-service.", "confidence": 0.82}
```

**logs agent** at 03:39:44: 2.67 s, 13578 tokens in (0 cached), 512 out, $0.00234, status 200, stop

```json
{"type": "json_object", "finding": "The log evidence localizes the symptom to ts-preserve-service. ts-preserve-service emits a new SEVERE dispatcherServlet exception: HttpClientErrorException$NotFound 404 Not Found, 0 lines before vs 1603 after, starting at 1757180559; its INFO preserve log rises from 9 before to 163 after, and its workload rises from 0.5455 to 6.684 while its error metric goes 0 to 1 and its latency-90 drops from 0.5821 s to 0.01701 s (i.e. it is failing fast rather than hanging). The caller view matches: call [ts-ui-dashboard -> ts-preserve-service] 0.0% failing before vs 80.2% after, 90% within 0.584 s before vs 4.37 s after, and call [ts-preserve-service -> ts-security-service] 0.0% failing before vs 100.0% after (90% within 0.0673 s before vs 0.00859 s after) — ts-preserve-service's calls to ts-security-service are the only failing downstream dependency, and ts-security-service itself shows no error metric (0 before, 0 after) and its own latency-90 improved (0.06211 s before vs 0.004235 s after), consistent with the fault being on the preserve-service side or on the preserve->security path rather than inside ts-security-service. Most other ts-preserve-service downstream calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show 133/39 requests before and none after, reflecting the drop in successful traffic. Also noted: ts-delivery-service and ts-notification-service each log a consumer restart ('Restarting Consumer...', 0 before, 1 after) around 1757180578-1757180580 with 'Failed to check/redeclare auto-delete queue(s)' unchanged at 48 before/48 after, and ts-verification-code-service shows a new verifyCode receivedCode line (0 before, 1 after) at 1757180558 — these look incidental rather than causal. No service shows missing CPU/memory readings after the onset time, so no service appears to have been gone.", "confidence": 0.75}
```

**main agent** at 03:39:47: 1.71 s, 3145 tokens in (0 cached), 403 out, $0.00071, status 200, stop

```json
{"title": "ts-preserve-service 404 endpoint fault breaks preserve flow", "summary": "ts-preserve-service began returning 404 Not Found errors for its downstream calls to ts-security-service, causing 80.2% of ts-ui-dashboard requests to ts-preserve-service to fail. Because the preserve path failed, traffic to ts-preserve-service's other downstream services dropped to zero, while ts-security-service itself remained healthy.", "cause": "ts-preserve-service is the root cause. Its own error metric rose from 0 to 1, its workload jumped from 0.5455 to 6.684, and its logs show 1603 SEVERE dispatcherServlet HttpClientErrorException$NotFound 404 lines after 1757180559 (0 before). Its calls to ts-security-service went from 0.0% failing to 100.0% failing, while ts-security-service itself stayed healthy: error mean 0 before and after, latency-90 improved from 0.06211 s to 0.004235 s, and CPU/memory remained normal. The failure propagated to users through call [ts-ui-dashboard -> ts-preserve-service], which went from 0.0% failing and 90% within 0.584 s to 80.2% failing and 4.37 s. Other ts-preserve-service downstream calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show requests before and none after, consistent with the broken preserve path suppressing traffic.", "root_causes": [{"service": "ts-preserve-service", "fault_type": "request_altered"}], "propagation": [{"from": "ts-preserve-service", "to": "ts-security-service"}, {"from": "ts-preserve-service", "to": "ts-ui-dashboard"}]}
```

## Try 2

**security agent** at 03:39:51: 2.14 s, 13573 tokens in (13439 cached), 403 out, $0.00030, status 200, stop

```json
{"type":"json_object","finding":"No authentication, permission, or credential evidence points to a cause. Authentication and authorization paths stayed healthy: ts-ui-dashboard -> ts-auth-service 0.0% failing before and after (90% within 0.101 s before, 0.135 s after); ts-auth-service -> ts-verification-code-service 0.0% failing before and after; ts-auth-service -> mysql 0.0% failing before and after; ts-auth-service_error mean 0 before and 0 after; ts-user-service -> mysql 0.0% failing before and after; ts-ui-dashboard -> ts-user-service 0.0% failing before and after; ts-ui-dashboard -> ts-verification-code-service 0.0% failing before and after. The ts-verification-code-service WARN lines (Code not found, Cookie not found) appear at similar rates before and after (2010 before, 348 after), consistent with normal unauthenticated login traffic. The only failure/authorization-adjacent anomaly is ts-preserve-service -> ts-security-service: 0.0% failing before, 100.0% after (90% within 0.0673 s before, 0.00859 s after), with ts-preserve-service_error going from 0 to 1 and ts-security-service_workload rising from 0.5455 to 6.684 while ts-security-service_error stayed 0 and its own latency improved (latency-90 0.06211 s before, 0.004235 s after). That pattern indicates the fault is at the caller ts-preserve-service or on the path to ts-security-service, not a credential or permission rejection by ts-security-service itself; ts-preserve-service also logged 1603 SEVERE 404 Not Found exceptions after the onset. No credential, token, or permission error signatures were observed.","confidence":0.7}
```

**monitoring agent** at 03:39:51: 2.35 s, 13579 tokens in (13440 cached), 431 out, $0.00032, status 200, stop

```json
{"type": "json_object", "finding": "The user-visible failure is isolated to ts-ui-dashboard -> ts-preserve-service: 0.0% failing before vs 80.2% after, p90 0.584 s before vs 4.37 s after. ts-preserve-service itself changed from 0 error to error mean 1, latency-50 dropped 0.2397 s -> 0.01079 s and latency-90 0.5821 s -> 0.01701 s while workload rose 0.5455 -> 6.684 and CPU 0.09363 -> 0.4472, and its log shows 1603 new SEVERE dispatcherServlet 404 Not Found exceptions (0 before) at 1757180559. Its outbound calls to ts-security-service failed 100.0% after (0.0% before) with p90 0.0673 s before, 0.00859 s after, and calls to ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service and ts-user-service all stopped entirely after the onset (133/39 requests before, none after). ts-security-service itself has 0 errors, workload 0.5455 -> 6.684, and its latency improved (p90 0.06211 s -> 0.004235 s), with its own calls to mysql, ts-order-other-service and ts-order-service ceasing after; so the failure originates at ts-preserve-service (or on its path to ts-security-service), not at the callees. Other services show no errors and only reduced workload/CPU after 1757180556 (e.g. ts-ui-dashboard workload 26.42 -> 4.92, error 0 -> 0.07542, latency-90 0.09959 s -> 0.7908 s); mysql and rabbitmq CPU/memory are unchanged.", "confidence": 0.86}
```

**logs agent** at 03:39:51: 2.47 s, 13578 tokens in (13440 cached), 511 out, $0.00037, status 200, stop

```json
{"finding": "The user-visible failure is on the ts-ui-dashboard -> ts-preserve-service call: 0.0% failing before vs 80.2% after, and 90% latency 0.584 s before vs 4.37 s after. ts-preserve-service's own logs show a new SEVERE error that was absent before: 'Servlet.service() for servlet [dispatcherServlet] ... HttpClientErrorException$NotFound: 404 Not Found' with 0 similar lines before and 1603 after (at 1757180559), while its INFO '[preserve][Preserve Account order]' lines rose from 9 before to 163 after. Correspondingly ts-preserve-service_error went from mean 0 before to mean 1 after, and its workload rose from 0.5455 to 6.684, with cpu 0.09363 -> 0.4472. Its outbound call to ts-security-service is the only downstream call that fails: 'call [ts-preserve-service -> ts-security-service] 0.0% failing before, 100.0% after; 90% finished within 0.0673 s before, 0.00859 s after' (fast failures), whereas ts-security-service itself reports error mean 0 before and 0 after, and its own latency dropped (latency-50 0.02408 -> 0.002711, latency-90 0.06211 -> 0.004235) with workload rising 0.5455 -> 6.684. ts-security-service's calls to mysql (266 requests before, none after), ts-order-other-service (133 before, none after) and ts-order-service (131 before, none after) all stop after the onset, and many ts-preserve-service downstream calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service: 133/39 requests before, none after) also stop. Other services' own metrics (auth, basic, config, contacts, order, price, route, seat, station, train, travel, user, verification-code) show 0 errors and normal latency, so the fault is localized to the ts-preserve-service -> ts-security-service interaction (404 from ts-security-service), not to the downstream services' own health.", "confidence": 0.85}
```

**deployments agent** at 03:39:51: 2.59 s, 13579 tokens in (13440 cached), 407 out, $0.00031, status 200, stop

```json
{"type":"json_object","finding": "Deployment/state evidence: two services show restart signatures at the incident onset. ts-delivery-service logs 'Restarting Consumer@68608ea' with 0 similar lines before and 1 after at 1757180578, and ts-notification-service logs 'Restarting Consumer@be80a93' 0 before, 1 after at 1757180580; both also show 'Failed to check/redeclare auto-delete queue(s).' at 48 before / 48 after, so that error is chronic, not new. No service shows 'no CPU or memory readings after' a time: CPU/mem metrics are present for every service in both the 4min before and 4min after windows (e.g. ts-preserve-service_cpu 0.09363 before -> 0.4472 after, ts-preserve-service_mem 7.443e+08 -> 7.611e+08; ts-ui-dashboard_cpu 0.03635 -> 0.01048), so nothing was gone from monitoring; restarts of delivery/notification are the only explicit restart evidence and are not on the ts-ui-dashboard -> ts-preserve-service path that failed (80.2% after). ts-preserve-service itself did not restart: it stayed up with workload rising 0.5455 -> 6.684 and error 0 -> 1, while its call to ts-security-service went 0.0% failing -> 100.0% failing even though ts-security-service workload rose 0.5455 -> 6.684 with error 0 and latency-90 fell 0.06211 -> 0.004235, suggesting the failure is between them rather than in security's own readings. No direct deployment event (readiness failure, pod eviction, missing metrics) is shown for ts-preserve-service or ts-security-service.", "confidence": 0.55}
```

**topology agent** at 03:39:51: 3.17 s, 14319 tokens in (14080 cached), 581 out, $0.00043, status 200, stop

```json
{"finding": "The user-visible symptom is on the ts-ui-dashboard -> ts-preserve-service call: 0.0% failing before vs 80.2% after, and p90 0.584 s before vs 4.37 s after. Inside ts-preserve-service, the only downstream call that changed is ts-preserve-service -> ts-security-service, which went from 0.0% failing before to 100.0% failing after (5xx/exception), while its measured p90 actually dropped from 0.0673 s to 0.00859 s — i.e. fast failures, not slow responses. ts-preserve-service itself shows error mean 0 before vs 1 after, workload 0.5455 -> 6.684, and its own p90 latency 0.5821 s -> 0.01701 s, consistent with the caller now failing fast rather than waiting. All other ts-preserve-service dependencies (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show '133/39 requests before, none after', which reflects the aborted preserve flow rather than a fault in them. ts-security-service's own metrics are normal: error mean 0 before and after, latency-50 0.02408 -> 0.002711 s, latency-90 0.06211 -> 0.004235 s, workload 0.5455 -> 6.684, and its calls to mysql (266 before, none after) and to ts-order-service/ts-order-other-service (131/133 before, none after) simply stop being reached. Critically, ts-security-service still has CPU and memory readings after the incident time (cpu 0.08053 -> 0.1468, mem 7.765e+08 -> 8.065e+08), so it did not disappear. The evidence therefore points to the fault being at the ts-preserve-service side of the ts-preserve-service -> ts-security-service edge (e.g. a bad change/endpoint or proxy on the caller side, or a routing/network break between the two), not a resource or latency problem inside ts-security-service. The 404 Not Found exception logged by ts-preserve-service (0 before, 1603 after, starting 1757180559) is consistent with the broken dependency call. Note also that several services show 'requests before, none after' (e.g. ts-cancel-service, ts-inside-payment-service, ts-payment-service, ts-consign-price-service), but these are downstream of the aborted preserve/payment flows and their own metrics remain healthy.", "confidence": 0.72}
```

**main agent** at 03:39:54: 4.33 s, 3208 tokens in (384 cached), 547 out, $0.00075, status 200, stop

```json
{"title": "ts-preserve-service returns 404 on calls to ts-security-service, breaking ts-ui-dashboard preserves", "summary": "Starting around 1757180556, ts-preserve-service began failing with 404 Not Found when calling ts-security-service, logging 1603 SEVERE dispatcherServlet 404 exceptions from 1757180559. The preserve flow aborted, so ts-ui-dashboard saw 80.2% failing requests and p90 latency rising from 0.584 s to 4.37 s, while downstream preserve dependencies stopped receiving traffic entirely.", "cause": "The root cause is on the ts-preserve-service side of the ts-preserve-service -> ts-security-service edge, most consistent with a wrong endpoint/path or method (request_altered) rather than a fault in ts-security-service. Evidence: 'call [ts-preserve-service -> ts-security-service] 0.0% failing before, 100.0% after; 90% finished within 0.0673 s before, 0.00859 s after' (fast failures), while ts-security-service itself shows error mean 0 before and after, latency-90 0.06211 s -> 0.004235 s, workload 0.5455 -> 6.684, and still has CPU/memory readings after the onset (cpu 0.08053 -> 0.1468, mem 7.765e+08 -> 8.065e+08), so it did not disappear. ts-preserve-service logged 1603 new SEVERE 'Servlet.service() for servlet [dispatcherServlet] ... HttpClientErrorException$NotFound: 404 Not Found' exceptions (0 before, starting 1757180559), and its own error went from 0 to 1 with workload rising 0.5455 -> 6.684 and CPU 0.09363 -> 0.4472. Its other outbound calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) stopped entirely after the onset (133/39 requests before, none after), consistent with the preserve flow aborting at the failing security step. No CPU/memory shortage, restart, or network delay signature is present for ts-preserve-service or ts-security-service.", "root_causes": [{"service": "ts-preserve-service", "fault_type": "request_altered"}], "propagation": [{"from": "ts-preserve-service", "to": "ts-ui-dashboard"}]}
```

## Try 3

**monitoring agent** at 03:40:00: 2.21 s, 13579 tokens in (13440 cached), 408 out, $0.00031, status 200, stop

```json
{"type":"json_object","finding":"The user-facing symptom is isolated to ts-ui-dashboard -> ts-preserve-service: 0.0% failing before vs 80.2% after, and 90th percentile 0.584 s before vs 4.37 s after. ts-preserve-service itself shows workload rising from 0.5455 to 6.684 and error rate from 0 to 1, with CPU rising from 0.09363 to 0.4472 and memory from 7.443e+08 to 7.611e+08. Its outbound calls to ts-security-service fail 100.0% after (0.0% before), while ts-security-service's own readings look healthy: error mean stays 0, latency-50 drops from 0.02408 to 0.002711, latency-90 drops from 0.06211 to 0.004235, and workload rises from 0.5455 to 6.684. That pattern indicates the fault is at the caller ts-preserve-service or on the path to ts-security-service, not in ts-security-service itself. Consistent with this, ts-preserve-service logs show 1603 SEVERE HttpClientErrorException$NotFound 404 after (0 before). Other services' latency/error metrics are essentially unchanged (e.g., ts-auth-service error 0, ts-basic-service error 0, ts-order-service error 0), and no other call shows a comparable failure-rate jump. Separately, several services (ts-assurance-service, ts-cancel-service, ts-consign-price-service, ts-food-service, ts-inside-payment-service, ts-payment-service, ts-security-service) show 'requests before, none after' on some outbound calls, and ts-delivery-service/ts-notification-service log consumer restarts, but these are low-traffic or downstream effects rather than the primary failure path.","confidence":0.82}
```

**security agent** at 03:40:00: 2.21 s, 13573 tokens in (13439 cached), 400 out, $0.00030, status 200, stop

```json
{"type": "json_object", "finding": "Nothing of note in the access/authentication area. Authentication and credential-related paths stayed healthy: call [ts-ui-dashboard -> ts-auth-service] 0.0% failing before, 0.0% after, 90% within 0.101 s before, 0.135 s after; call [ts-auth-service -> mysql] 0.0% failing before and after; call [ts-auth-service -> ts-verification-code-service] 0.0% failing before and after. ts-auth-service_error stayed 0 before and after, and ts-verification-code-service_error stayed 0 before and after. ts-verification-code-service logs show only the pre-existing WARN pattern 'Get image code warn][Code not found' (2010 before, 348 after) and 'Verify code warn][Cookie not found' (2010 before, 348 after), matching the overall traffic drop rather than a new failure. ts-user-service calls from ts-ui-dashboard show 0.0% failing before, 0.0% after (90% within 0.00788 s before, 0.0088 s after) and ts-user-service_error stayed 0. Authorization failures are not the driver: the only failing edge is call [ts-preserve-service -> ts-security-service] 0.0% failing before, 100.0% after, with ts-security-service_error still 0 before and after and its own latency improving (latency-90 0.06211 s before, 0.004235 s after), which points to ts-preserve-service or the path to it rather than to credentials or permissions. ts-preserve-service logs show SEVERE 404 Not Found from dispatcherServlet (0 before, 1603 after) and ts-preserve-service_error 0 before, 1 after.", "confidence": 0.72}
```

**deployments agent** at 03:40:00: 2.62 s, 13579 tokens in (13440 cached), 405 out, $0.00030, status 200, stop

```json
{"type": "json_object","finding":"The decisive signal is the call [ts-preserve-service -> ts-security-service]: 0.0% failing before, 100.0% after, with latency-90 dropping from 0.0673 s to 0.00859 s (fast failures). ts-preserve-service itself shows error mean 0 -> 1, workload 0.5455 -> 6.684, latency-90 0.5821 s -> 0.01701 s, and its log is flooded with 404 Not Found errors (0 before, 1603 after, starting 1757180559). Meanwhile ts-security-service's own metrics stay healthy: error mean 0 before and after, latency-90 0.06211 s -> 0.004235 s, and it shows 266 calls to mysql and 133/131 calls to ts-order-other-service/ts-order-service before, none after, i.e. it is receiving no work after the change rather than failing internally. ts-ui-dashboard -> ts-preserve-service is 0.0% failing before, 80.2% after, 90% within 0.584 s -> 4.37 s, matching the user report; other dashboard calls stay normal. On restarts: ts-delivery-service and ts-notification-service each log a consumer restart (1 after, 0 before) and 48 'Failed to check/redeclare auto-delete queue(s)' before and after, but their CPU/memory readings continue and no call path to them is degraded, so these look like benign RabbitMQ consumer churn, not the cause. No service lost its CPU/memory readings, so nothing appears to have disappeared; the fault is at ts-preserve-service or on the ts-preserve-service -> ts-security-service path (e.g. a 404 on the security endpoint), not in ts-security-service's own processing.","confidence":0.74}
```

**topology agent** at 03:40:00: 2.68 s, 14319 tokens in (14080 cached), 505 out, $0.00038, status 200, stop

```json
{"finding": "The user-facing symptom is on the call ts-ui-dashboard -> ts-preserve-service: 0.0% failing before, 80.2% after, and p90 rose from 0.584 s to 4.37 s. ts-preserve-service itself shows a matching change: workload 0.5455 -> 6.684, error 0 -> 1, latency-90 0.5821 s -> 0.01701 s (its successful calls got faster because most now fail fast), and cpu 0.09363 -> 0.4472. In ts-preserve-service's own log, a new SEVERE 404 Not Found from dispatcherServlet appears 0 times before and 1603 times after, starting at 1757180559. Among ts-preserve-service's downstream dependencies, only the call ts-preserve-service -> ts-security-service changed: 0.0% failing before, 100.0% after (p90 0.0673 s -> 0.00859 s, i.e. immediate failures). All other ts-preserve-service dependencies (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show no failures; their 'none after' counts are just the collapse in traffic once preserve fails. ts-security-service's own metrics show no errors and no latency increase (latency-90 0.06211 s -> 0.004235 s), it kept running, and its calls to mysql and ts-order-service/ts-order-other-service show no failures before — but it shows '266 requests before, none after' to mysql and no successful call path after 1757180556, consistent with it rejecting requests with 404 at the entry point rather than being slow. So the evidence points to the fault boundary being the call ts-preserve-service -> ts-security-service (the preserve-to-security dependency returning 404), not to ts-ui-dashboard, ts-preserve-service's other callees, or mysql/rabbitmq. Note the many 'X requests before, none after' calls (e.g. ts-cancel-service, ts-inside-payment-service, ts-payment-service, ts-consign-price-service) reflect the overall traffic drop across the system after the incident, not independent failures.", "confidence": 0.72}
```

**logs agent** at 03:40:00: 5.22 s, 13578 tokens in (13440 cached), 604 out, $0.00042, status 200, stop

```json
{"type":"json_object","finding": "Log evidence points at ts-security-service as the downstream failure. ts-preserve-service logged 0 lines of 'SEVERE Servlet.service() ... HttpClientErrorException$NotFound: 404 Not Found' before 1757180559 and 1603 after, and its log volume for '[preserve][Preserve Account order]' rose from 9 before to 163 after; ts-preserve-service_workload rose from 0.5455 to 6.684 while ts-preserve-service_error went from mean 0 to 1. Consistently, the call line 'call [ts-preserve-service -> ts-security-service]' reports 0.0% failing before and 100.0% after (90% within 0.0673 s before, 0.00859 s after), whereas all other ts-preserve-service downstream calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show 133/39 requests before and none after, i.e. the request flow stopped at the security step. In ts-security-service itself, readings look healthy rather than degraded: ts-security-service_error stayed 0 before and after, latency actually fell (latency-50 0.02408 -> 0.002711, latency-90 0.06211 -> 0.004235), CPU rose modestly (0.08053 -> 0.1468) and mem 7.765e+08 -> 8.065e+08, and its own calls 'call [ts-security-service -> mysql]' (266 requests before, none after), '-> ts-order-other-service' (133 before, none after) and '-> ts-order-service' (131 before, none after) stopped entirely after the incident time. So ts-security-service was still running and fast, but the calls from ts-preserve-service to it failed 100% — the fault is at/between ts-preserve-service and ts-security-service, not in ts-security-service's own processing. Note: the 404 responses (1603) are logged by ts-preserve-service and it is the service whose calls to ts-security-service fail; ts-preserve-service's own workload increased 12x while its latency-90 dropped 0.5821 -> 0.01701, consistent with fast-failing requests. Separately, ts-delivery-service and ts-notification-service each logged one 'Restarting Consumer@...' line after the incident time, but their 'Failed to check/redeclare auto-delete queue(s)' error counts were unchanged (48 before, 48 after) and their CPU/mem were flat, so those look like unrelated restarts. No other service shows a failing call or a latency/error regression.", "confidence": 0.82}
```

**main agent** at 03:40:05: 2.41 s, 3194 tokens in (384 cached), 471 out, $0.00071, status 200, stop

```json
{
  "title": "ts-preserve-service returning 404 on ts-security-service calls, breaking ts-ui-dashboard",
  "summary": "Starting around 1757180556, ts-ui-dashboard requests to ts-preserve-service began failing 80.2% of the time and slowed to 4.37 s at p90. ts-preserve-service was issuing requests to ts-security-service that failed 100% with 404 Not Found, while ts-security-service itself remained healthy and simply stopped receiving work.",
  "cause": "The fault is at ts-preserve-service, which began returning fast 404 Not Found errors on its calls to ts-security-service. Evidence: call [ts-preserve-service -> ts-security-service] went from 0.0% failing to 100.0% failing, with latency-90 dropping from 0.0673 s to 0.00859 s (fast failures). ts-preserve-service logs show 1603 SEVERE HttpClientErrorException$NotFound 404 Not Found entries after 1757180559 versus 0 before. ts-preserve-service error mean rose from 0 to 1 and workload from 0.5455 to 6.684, while its latency-90 fell from 0.5821 s to 0.01701 s, consistent with fast-failing requests. ts-security-service's own metrics stayed healthy: error mean 0 before and after, latency-90 fell from 0.06211 s to 0.004235 s, and its calls to mysql (266 before, none after) and ts-order-service/ts-order-other-service (131/133 before, none after) stopped because it received no traffic. The user-facing call [ts-ui-dashboard -> ts-preserve-service] shows 0.0% failing before vs 80.2% after and 90% within 0.584 s before vs 4.37 s after, matching the reported symptom.",
  "root_causes": [
    {
      "service": "ts-preserve-service",
      "fault_type": "request_altered"
    }
  ],
  "propagation": [
    {
      "from": "ts-preserve-service",
      "to": "ts-ui-dashboard"
    }
  ]
}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | ts-preserve-service began returning 404 Not Found errors for its downstream calls to ts-security-service | a negated number cannot be checked |
| not_enough_evidence | The 404 errors caused 80.2% of ts-ui-dashboard requests to ts-preserve-service to fail | ts-ui-dashboard -> ts-preserve-service: its count is not recorded |
| not_enough_evidence | Because the preserve path failed, traffic to ts-preserve-service's other downstream services dropped to zero | it is about something the records do not cover |
| not_enough_evidence | ts-security-service itself remained healthy | it makes no statement the records cover |
| not_enough_evidence | ts-preserve-service is the root cause | it makes no statement the records cover |
| not_enough_evidence | ts-preserve-service's own error metric rose from 0 to 1 | ts-preserve-service error went from 0 to 1; not checked: s |
| not_enough_evidence | ts-preserve-service's workload jumped from 0.5455 to 6.684 | ts-preserve-service workload went from 0.5455 to 6.684; not checked: s |
| not_enough_evidence | ts-preserve-service logs show 1603 SEVERE dispatcherServlet HttpClientErrorException$NotFound 404 lines after 1757180559, with 0 before | it makes no statement the records cover |
| supported | ts-preserve-service's calls to ts-security-service went from 0.0% failing to 100.0% failing | ts-preserve-service -> ts-security-service: share went from 0 to 100 |
| not_enough_evidence | ts-security-service's error mean was 0 before and after | ts-security-service error went from 0 to 0; not checked: s |
| not_enough_evidence | ts-security-service's latency-90 improved from 0.06211 s to 0.004235 s | ts-security-service latency-90 went from 0.06211 to 0.004235; not checked: s |
| not_enough_evidence | ts-security-service's CPU and memory remained normal | ts-security-service cpu went from 0.08053 to 0.1468: it changed clearly; not checked: s remained |
| not_enough_evidence | The failure propagated to users through the call [ts-ui-dashboard -> ts-preserve-service] | ts-ui-dashboard -> ts-preserve-service: it states no change or value to check |
| supported | The call [ts-ui-dashboard -> ts-preserve-service] went from 0.0% failing and 90% within 0.584 s to 80.2% failing and 4.37 s | ts-ui-dashboard -> ts-preserve-service: share went from 0 to 80.2; time went from 0.584 to 4.37 |
| not_enough_evidence | Other ts-preserve-service downstream calls (ts-assurance-service, ts-basic-service, ts-contacts-service, ts-food-service, ts-order-service, ts-seat-service, ts-travel-service, ts-user-service) show requests before and none after | it makes no statement the records cover |
| not_enough_evidence | The absence of requests to other ts-preserve-service downstream services is consistent with the broken preserve path suppressing traffic | it is about something the records do not cover |
