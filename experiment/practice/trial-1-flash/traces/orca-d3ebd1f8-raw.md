# orca-d3ebd1f8, raw

- System: ts
- True cause: ts-travel-plan-service (code_error)
- Cost: $0.0194 for 21 calls, 31.3 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | ts-travel-plan-service (code_error) | yes | yes |
| 2 | ts-travel-plan-service (code_error) | yes | yes |
| 3 | ts-travel-plan-service (code_error) | yes | yes |

## What users noticed

Users report slow or failing requests on ts-ui-dashboard. Page 1: 0.0% failing before, 83.7% after; 90% finished within 1.42 s before, 3.82 s after. Page 2: 0.0% failing before, 82.9% after; 90% finished within 1.08 s before, 3.75 s after. Page 3: 0.0% failing before, 81.4% after; 90% finished within 0.98 s before, 3.83 s after

## Evidence shown (332 lines)

```text
log [ts-assurance-service] INFO [getAllAssuranceType][Get Assurance Type] (similar lines: 105 before, 8 after) (at 1753265019)
log [ts-auth-service] INFO [getToken][success][USER TOKEN: <TOKEN> USER ID: <ID>] (similar lines: 787 before, 98 after) (at 1753265019)
log [ts-basic-service] INFO [queryForTravels][Query for travels][Travels: [Travel(trip=Trip(id=<ID>, tripId=Z1234, trainTypeName=ZhiDa, routeId=<ID>, startStationName=shanghai, stationsName=nanjing, terminalStationName=beijing, startTime=2013-05-04 09:51:52, endTime=2013-05-04 15:51:52), startPlace=taiyuan, endPlace=shanghai,  (similar lines: 19 before, 3 after) (at 1753265041)
log [ts-cancel-service] INFO [calculate][Calculate Cancel Refund][OrderId: <ID>] (similar lines: 5 before, 1 after) (at 1753265021)
log [ts-config-service] INFO [retrieve][Retrieve config][configName: DirectTicketAllocationProportion] (similar lines: 2069 before, 96 after) (at 1753265019)
log [ts-consign-price-service] INFO [getPriceByWeightAndRegion][Get price by weight and region][weight: 16.917076287682264, region: false] (similar lines: 9 before, 1 after) (at 1753265042)
log [ts-consign-service] TRACE binding parameter [2] as [VARCHAR] - [Dr. Tanya Lubowitz] (similar lines: 0 before, 1 after) (at 1753265042)
log [ts-consign-service] WARN [queryByOrderId][No Content according to orderId][orderId: <ID>] (similar lines: 9 before, 1 after) (at 1753265042)
log [ts-contacts-service] INFO FIND CONTACTS BY ID: <ID> (similar lines: 105 before, 8 after) (at 1753265019)
log [ts-delivery-service] INFO Restarting Consumer@44ace45: tags=[[]], channel=null, acknowledgeMode=AUTO local queue size=0 (similar lines: 0 before, 1 after) (at 1753265065)
log [ts-delivery-service] ERROR Failed to check/redeclare auto-delete queue(s). (similar lines: 33 before, 33 after) (at 1753265022)
log [ts-food-service] INFO [getAllFood][get All Food with info][data:2025-07-23 start:shanghai end:taiyuan tripid:Z1234] (similar lines: 31 before, 4 after) (at 1753265065)
log [ts-food-service] ERROR [getAllFood][reGetTrainFoodListResult][Get the Get Food Request Failed!][date: 2025-07-23, tripId: Z1236] (similar lines: 175 before, 13 after) (at 1753265040)
log [ts-food-service] ERROR [createFoodOrder][AddFoodOrder][send delivery info to mq error][exception: org.springframework.amqp.AmqpIOException: java.io.IOException] (similar lines: 41 before, 2 after) (at 1753265020)
log [ts-inside-payment-service] INFO [drawBack][draw back payment][userId: <ID>, money: 200.00] (similar lines: 5 before, 1 after) (at 1753265021)
log [ts-notification-service] INFO Restarting Consumer@4d29af2: tags=[[]], channel=null, acknowledgeMode=AUTO local queue size=0 (similar lines: 0 before, 1 after) (at 1753265052)
log [ts-notification-service] ERROR Failed to check/redeclare auto-delete queue(s). (similar lines: 33 before, 33 after) (at 1753265024)
log [ts-order-other-service] INFO [queryOrdersForRefresh][Query Orders][for LoginId:<ID>] (similar lines: 346 before, 34 after) (at 1753265019)
log [ts-order-other-service] WARN [getSoldTickets][Seat][No content][seat from date: 2025-08-20, train number: T1235 (similar lines: 150 before, 10 after) (at 1753265065)
log [ts-order-other-service] WARN [getSoldTickets][Seat][No content][seat from date: 2025-08-10, train number: Z1236 (similar lines: 562 before, 26 after) (at 1753265040)
log [ts-order-service] INFO [saveChanges][Save Order Info][OrderId:<ID>] (similar lines: 5 before, 1 after) (at 1753265021)
log [ts-order-service] ERROR [create][Order Create Fail][Order already exists][OrderId: <ID>] (similar lines: 64 before, 6 after) (at 1753265041)
log [ts-order-service] WARN [getSoldTickets][Seat][Left ticket info is empty][seat from date: 2025-07-29, train number: G1235] (similar lines: 522 before, 12 after) (at 1753265019)
log [ts-payment-service] INFO [pay][Pay][PaymentId: null] (similar lines: 36 before, 1 after) (at 1753265043)
log [ts-preserve-service] INFO [preserve][Preserve Account order][from nanjing to shanghai at 2025-07-29] (similar lines: 71 before, 7 after) (at 1753265019)
log [ts-preserve-service] ERROR [preserve][Step 4][Do Order][Create Order Fail][OrderId: <ID>, Reason: Order already exist] (similar lines: 64 before, 6 after) (at 1753265041)
log [ts-price-service] INFO [findByRouteIdAndTrainType][Query price][routeId and Train Type: [<ID>:TeKuai, <ID>:ZhiDa]] (similar lines: 40 before, 5 after) (at 1753265065)
log [ts-route-service] INFO [getAllRoutes][Query all routes] (similar lines: 382 before, 57 after) (at 1753265019)
log [ts-seat-service] INFO [getLeftTicketOfInterval][Seat request][request:Seat(travelDate=2025-08-06, trainNumber=Z1236, startStation=taiyuan, destStation=shanghai, seatType=2, totalNum=2147483647, stations=[taiyuan, shijiazhuang, nanjing, shanghai])] (similar lines: 52 before, 6 after) (at 1753265041)
log [ts-security-service] INFO [check][Check Security][Check Account Id: <ID>] (similar lines: 105 before, 8 after) (at 1753265019)
log [ts-station-food-service] INFO [Food Map Service][Get FoodStores By StationNames] (similar lines: 124 before, 8 after) (at 1753265019)
log [ts-station-service] INFO [queryForIdBatch][Query stations for id batch][StationNameNumbers: 2] (similar lines: 437 before, 34 after) (at 1753265019)
log [ts-train-food-service] INFO [Food Map Service][Get TrainFoods By TripId] (similar lines: 299 before, 21 after) (at 1753265019)
log [ts-train-service] INFO [query][Query train] (similar lines: 240 before, 34 after) (at 1753265019)
log [ts-travel-plan-service] SEVERE Servlet.service() for servlet [dispatcherServlet] in context with path [] threw exception [Request processing failed; nested exception is java.lang.IllegalArgumentException: URI is not absolute] with root cause (similar lines: 0 before, 1940 after) (at 1753265019)
log [ts-travel-plan-service] INFO [getCheapest][Search Cheapest][start: suzhou,end: shanghai,time: 2025-08-08] (similar lines: 48 before, 724 after) (at 1753265023)
log [ts-travel-service] INFO [getTicketsByBatch][Ts-basic-service response status is 0][response is: Response(status=0, msg=no travel info available, data=null)] (similar lines: 107 before, 11 after) (at 1753265040)
log [ts-travel2-service] INFO [getRestTicketNumber][Seat request][request: Seat(travelDate=2025-08-06, trainNumber=Z1236, startStation=taiyuan, destStation=shanghai, seatType=2, totalNum=2147483647, stations=[taiyuan, shijiazhuang, nanjing, shanghai])] (similar lines: 52 before, 6 after) (at 1753265041)
log [ts-ui-dashboard] ERROR {"level":"error","ts":1753265023.4166114,"logger":"http.log.access.log0","msg":"handled request","request":{"remote_ip":"10.0.5.198","remote_port":"45130","client_ip":"10.0.5.198","proto":"HTTP/1.1","method":"POST","host":"ts-ui-dashboard:8080","uri":"/api/v1/travelplanservice/travelPlan/quickest"," (similar lines: 0 before, 56 after) (at 1753265023)
log [ts-ui-dashboard] ERROR {"level":"error","ts":1753265048.8238447,"logger":"http.log.access.log0","msg":"handled request","request":{"remote_ip":"10.0.5.198","remote_port":"33354","client_ip":"10.0.5.198","proto":"HTTP/1.1","method":"POST","host":"ts-ui-dashboard:8080","uri":"/api/v1/travelplanservice/travelPlan/minStation" (similar lines: 0 before, 27 after) (at 1753265048)
log [ts-ui-dashboard] ERROR {"level":"error","ts":1753265029.733174,"logger":"http.log.access.log0","msg":"handled request","request":{"remote_ip":"10.0.5.198","remote_port":"50086","client_ip":"10.0.5.198","proto":"HTTP/1.1","method":"POST","host":"ts-ui-dashboard:8080","uri":"/api/v1/travelplanservice/travelPlan/quickest","h (similar lines: 0 before, 18 after) (at 1753265029)
log [ts-user-service] INFO [getUserByUserId][Get user by user id][UserId: <ID>] (similar lines: 833 before, 101 after) (at 1753265019)
log [ts-verification-code-service] INFO [verifyCode][receivedCode: 2Dh2sV] (similar lines: 0 before, 1 after) (at 1753265042)
log [ts-verification-code-service] WARN [verifyCode][Get image code warn][Code not found][CookieId: 0AA2C3E842134807A3CF02F1CCF52EFF] (similar lines: 1578 before, 192 after) (at 1753265019)
log [ts-verification-code-service] WARN [verifyCode][Verify code warn][Cookie not found][Path Info: null] (similar lines: 1578 before, 192 after) (at 1753265019)
metric mysql_cpu: mean 0.03368 in the 4min before 1753265019, 0.00702 in the 4min after
metric mysql_mem: mean 3.231e+08 in the 4min before 1753265019, 3.23e+08 in the 4min after
metric ts-admin-travel-service_cpu: mean 0.004767 in the 4min before 1753265019, 0.004223 in the 4min after
metric ts-auth-service_workload: mean 3.287 in the 4min before 1753265019, 0.4017 in the 4min after
metric ts-auth-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-auth-service_latency-50: mean 0.08889 in the 4min before 1753265019, 0.08917 in the 4min after
metric ts-auth-service_latency-90: mean 0.1045 in the 4min before 1753265019, 0.09627 in the 4min after
metric ts-basic-service_workload: mean 3.075 in the 4min before 1753265019, 0.2092 in the 4min after
metric ts-basic-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-basic-service_latency-50: mean 0.03454 in the 4min before 1753265019, 0.03274 in the 4min after
metric ts-basic-service_latency-90: mean 0.07188 in the 4min before 1753265019, 0.04305 in the 4min after
metric ts-cancel-service_workload: mean 0.04166 in the 4min before 1753265019, 0.00837 in the 4min after
metric ts-cancel-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-admin-travel-service_mem: mean 6.851e+08 in the 4min before 1753265019, 6.851e+08 in the 4min after
metric ts-cancel-service_latency-50: mean 0.02119 in the 4min before 1753265019, 0.0185 in the 4min after
metric ts-cancel-service_latency-90: mean 0.06525 in the 4min before 1753265019, 0.0185 in the 4min after
metric ts-config-service_workload: mean 8.62 in the 4min before 1753265019, 0.4017 in the 4min after
metric ts-config-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-config-service_latency-50: mean 0.003051 in the 4min before 1753265019, 0.002861 in the 4min after
metric ts-config-service_latency-90: mean 0.00417 in the 4min before 1753265019, 0.003934 in the 4min after
metric ts-consign-price-service_workload: mean 0.0375 in the 4min before 1753265019, 0.004185 in the 4min after
metric ts-consign-price-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-consign-price-service_latency-50: mean 0.01098 in the 4min before 1753265019, 0.009936 in the 4min after
metric ts-consign-price-service_latency-90: mean 0.01553 in the 4min before 1753265019, 0.009936 in the 4min after
metric ts-admin-user-service_cpu: mean 0.004643 in the 4min before 1753265019, 0.01859 in the 4min after
metric ts-consign-service_workload: mean 0.3375 in the 4min before 1753265019, 0.04185 in the 4min after
metric ts-consign-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-consign-service_latency-50: mean 0.00848 in the 4min before 1753265019, 0.008011 in the 4min after
metric ts-consign-service_latency-90: mean 0.03321 in the 4min before 1753265019, 0.01209 in the 4min after
metric ts-contacts-service_workload: mean 1.683 in the 4min before 1753265019, 0.1214 in the 4min after
metric ts-contacts-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-contacts-service_latency-50: mean 0.005803 in the 4min before 1753265019, 0.005234 in the 4min after
metric ts-contacts-service_latency-90: mean 0.008922 in the 4min before 1753265019, 0.00717 in the 4min after
metric ts-food-service_workload: mean 1.417 in the 4min before 1753265019, 0.09625 in the 4min after
metric ts-food-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-admin-user-service_mem: mean 6.791e+08 in the 4min before 1753265019, 6.828e+08 in the 4min after
metric ts-food-service_latency-50: mean 0.03108 in the 4min before 1753265019, 0.01796 in the 4min after
metric ts-food-service_latency-90: mean 1.156 in the 4min before 1753265019, 0.04696 in the 4min after
metric ts-inside-payment-service_workload: mean 0.1708 in the 4min before 1753265019, 0.00837 in the 4min after
metric ts-inside-payment-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-inside-payment-service_latency-50: mean 0.05587 in the 4min before 1753265019, 0.00902 in the 4min after
metric ts-inside-payment-service_latency-90: mean 0.1104 in the 4min before 1753265019, 0.00902 in the 4min after
metric ts-order-other-service_workload: mean 5.212 in the 4min before 1753265019, 0.3264 in the 4min after
metric ts-order-other-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-order-other-service_latency-50: mean 0.003689 in the 4min before 1753265019, 0.003584 in the 4min after
metric ts-order-other-service_latency-90: mean 0.0054 in the 4min before 1753265019, 0.005183 in the 4min after
metric ts-assurance-service_cpu: mean 0.02132 in the 4min before 1753265019, 0.005981 in the 4min after
metric ts-order-service_workload: mean 8.403 in the 4min before 1753265019, 0.5147 in the 4min after
metric ts-order-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-order-service_latency-50: mean 0.003458 in the 4min before 1753265019, 0.003326 in the 4min after
metric ts-order-service_latency-90: mean 0.005466 in the 4min before 1753265019, 0.004858 in the 4min after
metric ts-payment-service_workload: mean 0.15 in the 4min before 1753265019, 0.004185 in the 4min after
metric ts-payment-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-payment-service_latency-50: mean 0.01709 in the 4min before 1753265019, 0.01222 in the 4min after
metric ts-payment-service_latency-90: mean 0.03121 in the 4min before 1753265019, 0.01222 in the 4min after
metric ts-preserve-service_workload: mean 0.4375 in the 4min before 1753265019, 0.03348 in the 4min after
metric ts-preserve-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-assurance-service_mem: mean 7.808e+08 in the 4min before 1753265019, 7.85e+08 in the 4min after
metric ts-preserve-service_latency-50: mean 0.4609 in the 4min before 1753265019, 0.1975 in the 4min after
metric ts-preserve-service_latency-90: mean 1.576 in the 4min before 1753265019, 1.358 in the 4min after
metric ts-price-service_workload: mean 2.441 in the 4min before 1753265019, 0.1548 in the 4min after
metric ts-price-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-price-service_latency-50: mean 0.004346 in the 4min before 1753265019, 0.004169 in the 4min after
metric ts-price-service_latency-90: mean 0.007164 in the 4min before 1753265019, 0.005594 in the 4min after
metric ts-route-plan-service_workload: mean 0.5916 in the 4min before 1753265019, 0 in the 4min after
metric ts-route-service_workload: mean 6.708 in the 4min before 1753265019, 0.4813 in the 4min after
metric ts-route-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-route-service_latency-50: mean 0.004619 in the 4min before 1753265019, 0.005885 in the 4min after
metric ts-auth-service_cpu: mean 0.4416 in the 4min before 1753265019, 0.0825 in the 4min after
metric ts-route-service_latency-90: mean 0.008206 in the 4min before 1753265019, 0.007748 in the 4min after
metric ts-seat-service_workload: mean 9.053 in the 4min before 1753265019, 0.4352 in the 4min after
metric ts-seat-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-seat-service_latency-50: mean 0.01474 in the 4min before 1753265019, 0.01373 in the 4min after
metric ts-seat-service_latency-90: mean 0.0256 in the 4min before 1753265019, 0.01653 in the 4min after
metric ts-security-service_workload: mean 0.4375 in the 4min before 1753265019, 0.03348 in the 4min after
metric ts-security-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-security-service_latency-50: mean 0.02353 in the 4min before 1753265019, 0.02257 in the 4min after
metric ts-security-service_latency-90: mean 0.04829 in the 4min before 1753265019, 0.02781 in the 4min after
metric ts-station-food-service_workload: mean 0.5166 in the 4min before 1753265019, 0.03348 in the 4min after
metric ts-auth-service_mem: mean 8.014e+08 in the 4min before 1753265019, 8.074e+08 in the 4min after
metric ts-station-food-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-station-food-service_latency-50: mean 0.008412 in the 4min before 1753265019, 0.008199 in the 4min after
metric ts-station-food-service_latency-90: mean 0.01212 in the 4min before 1753265019, 0.009626 in the 4min after
metric ts-station-service_workload: mean 4.329 in the 4min before 1753265019, 0.2762 in the 4min after
metric ts-station-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-station-service_latency-50: mean 0.003087 in the 4min before 1753265019, 0.002851 in the 4min after
metric ts-station-service_latency-90: mean 0.004261 in the 4min before 1753265019, 0.003306 in the 4min after
metric ts-train-food-service_workload: mean 1.246 in the 4min before 1753265019, 0.08788 in the 4min after
metric ts-train-food-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-train-food-service_latency-50: mean 0.004938 in the 4min before 1753265019, 0.004652 in the 4min after
metric ts-avatar-service_cpu: mean 0.00692 in the 4min before 1753265019, 0.00657 in the 4min after
metric ts-train-food-service_latency-90: mean 0.008 in the 4min before 1753265019, 0.007851 in the 4min after
metric ts-train-service_workload: mean 5.416 in the 4min before 1753265019, 0.3515 in the 4min after
metric ts-train-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-train-service_latency-50: mean 0.003658 in the 4min before 1753265019, 0.003993 in the 4min after
metric ts-train-service_latency-90: mean 0.005629 in the 4min before 1753265019, 0.005497 in the 4min after
metric ts-travel-plan-service_workload: mean 0.5916 in the 4min before 1753265019, 8.119 in the 4min after
metric ts-travel-plan-service_error: mean 0 in the 4min before 1753265019, 1 in the 4min after
metric ts-travel-plan-service_latency-50: mean 0.4212 in the 4min before 1753265019, 0.003444 in the 4min after
metric ts-travel-plan-service_latency-90: mean 1.094 in the 4min before 1753265019, 0.004581 in the 4min after
metric ts-travel-service_workload: mean 2.812 in the 4min before 1753265019, 0.1465 in the 4min after
metric ts-avatar-service_mem: mean 2.051e+08 in the 4min before 1753265019, 2.058e+08 in the 4min after
metric ts-travel-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-travel-service_latency-50: mean 0.03583 in the 4min before 1753265019, 0.07307 in the 4min after
metric ts-travel-service_latency-90: mean 0.1892 in the 4min before 1753265019, 0.1528 in the 4min after
metric ts-travel2-service_workload: mean 1.671 in the 4min before 1753265019, 0.06277 in the 4min after
metric ts-travel2-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-travel2-service_latency-50: mean 0.08276 in the 4min before 1753265019, 0.1002 in the 4min after
metric ts-travel2-service_latency-90: mean 0.2053 in the 4min before 1753265019, 0.1328 in the 4min after
metric ts-ui-dashboard_workload: mean 20.81 in the 4min before 1753265019, 2.875 in the 4min after
metric ts-ui-dashboard_error: mean 0 in the 4min before 1753265019, 0.1601 in the 4min after
metric ts-ui-dashboard_latency-50: mean 0.008368 in the 4min before 1753265019, 0.009348 in the 4min after
metric rabbitmq_cpu: mean 0.009446 in the 4min before 1753265019, 0.009081 in the 4min after
metric ts-basic-service_cpu: mean 0.3082 in the 4min before 1753265019, 0.02847 in the 4min after
metric ts-ui-dashboard_latency-90: mean 0.1066 in the 4min before 1753265019, 3.546 in the 4min after
metric ts-user-service_workload: mean 3.471 in the 4min before 1753265019, 0.4227 in the 4min after
metric ts-user-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-user-service_latency-50: mean 0.003945 in the 4min before 1753265019, 0.00361 in the 4min after
metric ts-user-service_latency-90: mean 0.005628 in the 4min before 1753265019, 0.004616 in the 4min after
metric ts-verification-code-service_workload: mean 6.574 in the 4min before 1753265019, 0.8035 in the 4min after
metric ts-verification-code-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-verification-code-service_latency-50: mean 0.002311 in the 4min before 1753265019, 0.00216 in the 4min after
metric ts-verification-code-service_latency-90: mean 0.003009 in the 4min before 1753265019, 0.002727 in the 4min after
metric ts-basic-service_mem: mean 7.461e+08 in the 4min before 1753265019, 7.649e+08 in the 4min after
metric ts-cancel-service_cpu: mean 0.006855 in the 4min before 1753265019, 0.005135 in the 4min after
metric ts-cancel-service_mem: mean 6.718e+08 in the 4min before 1753265019, 6.734e+08 in the 4min after
metric ts-config-service_cpu: mean 0.08495 in the 4min before 1753265019, 0.01082 in the 4min after
metric ts-config-service_mem: mean 7.982e+08 in the 4min before 1753265019, 8.03e+08 in the 4min after
metric ts-consign-price-service_cpu: mean 0.03329 in the 4min before 1753265019, 0.004594 in the 4min after
metric ts-consign-price-service_mem: mean 7.676e+08 in the 4min before 1753265019, 7.708e+08 in the 4min after
metric ts-consign-service_cpu: mean 0.07978 in the 4min before 1753265019, 0.006883 in the 4min after
metric ts-consign-service_mem: mean 7.845e+08 in the 4min before 1753265019, 7.905e+08 in the 4min after
metric rabbitmq_mem: mean 2.075e+08 in the 4min before 1753265019, 2.078e+08 in the 4min after
metric ts-contacts-service_cpu: mean 0.05141 in the 4min before 1753265019, 0.01305 in the 4min after
metric ts-contacts-service_mem: mean 8.259e+08 in the 4min before 1753265019, 8.37e+08 in the 4min after
metric ts-delivery-service_cpu: mean 0.008278 in the 4min before 1753265019, 0.007398 in the 4min after
metric ts-delivery-service_mem: mean 7.347e+08 in the 4min before 1753265019, 7.358e+08 in the 4min after
metric ts-execute-service_cpu: mean 0.004932 in the 4min before 1753265019, 0.004225 in the 4min after
metric ts-execute-service_mem: mean 7.016e+08 in the 4min before 1753265019, 7.015e+08 in the 4min after
metric ts-food-delivery-service_cpu: mean 0.004906 in the 4min before 1753265019, 0.004514 in the 4min after
metric ts-food-delivery-service_mem: mean 7.641e+08 in the 4min before 1753265019, 7.64e+08 in the 4min after
metric ts-food-service_cpu: mean 0.1393 in the 4min before 1753265019, 0.007915 in the 4min after
metric ts-food-service_mem: mean 8.184e+08 in the 4min before 1753265019, 8.273e+08 in the 4min after
metric ts-admin-basic-info-service_cpu: mean 0.004761 in the 4min before 1753265019, 0.004272 in the 4min after
metric ts-gateway-service_cpu: mean 0.00476 in the 4min before 1753265019, 0.004341 in the 4min after
metric ts-gateway-service_mem: mean 7.019e+08 in the 4min before 1753265019, 7.019e+08 in the 4min after
metric ts-inside-payment-service_cpu: mean 0.03131 in the 4min before 1753265019, 0.00784 in the 4min after
metric ts-inside-payment-service_mem: mean 8.057e+08 in the 4min before 1753265019, 8.05e+08 in the 4min after
metric ts-news-service_cpu: mean 5.218e-05 in the 4min before 1753265019, 6.089e-05 in the 4min after
metric ts-news-service_mem: mean 1.164e+07 in the 4min before 1753265019, 1.168e+07 in the 4min after
metric ts-notification-service_cpu: mean 0.008925 in the 4min before 1753265019, 0.007489 in the 4min after
metric ts-notification-service_mem: mean 7.807e+08 in the 4min before 1753265019, 7.82e+08 in the 4min after
metric ts-order-other-service_cpu: mean 0.1333 in the 4min before 1753265019, 0.009655 in the 4min after
metric ts-order-other-service_mem: mean 7.833e+08 in the 4min before 1753265019, 7.915e+08 in the 4min after
metric ts-admin-basic-info-service_mem: mean 6.811e+08 in the 4min before 1753265019, 6.811e+08 in the 4min after
metric ts-order-service_cpu: mean 0.145 in the 4min before 1753265019, 0.01427 in the 4min after
metric ts-order-service_mem: mean 8.151e+08 in the 4min before 1753265019, 8.257e+08 in the 4min after
metric ts-payment-service_cpu: mean 0.1589 in the 4min before 1753265019, 0.006215 in the 4min after
metric ts-payment-service_mem: mean 7.627e+08 in the 4min before 1753265019, 7.673e+08 in the 4min after
metric ts-preserve-other-service_cpu: mean 0.00464 in the 4min before 1753265019, 0.004207 in the 4min after
metric ts-preserve-other-service_mem: mean 6.683e+08 in the 4min before 1753265019, 6.683e+08 in the 4min after
metric ts-preserve-service_cpu: mean 0.07335 in the 4min before 1753265019, 0.01315 in the 4min after
metric ts-preserve-service_mem: mean 7.306e+08 in the 4min before 1753265019, 7.328e+08 in the 4min after
metric ts-price-service_cpu: mean 0.07519 in the 4min before 1753265019, 0.007991 in the 4min after
metric ts-price-service_mem: mean 8.066e+08 in the 4min before 1753265019, 8.116e+08 in the 4min after
metric ts-admin-order-service_cpu: mean 0.01811 in the 4min before 1753265019, 0.004299 in the 4min after
metric ts-rebook-service_cpu: mean 0.005444 in the 4min before 1753265019, 0.004534 in the 4min after
metric ts-rebook-service_mem: mean 6.829e+08 in the 4min before 1753265019, 6.83e+08 in the 4min after
metric ts-route-plan-service_cpu: mean 0.07091 in the 4min before 1753265019, 0.01173 in the 4min after
metric ts-route-plan-service_mem: mean 6.993e+08 in the 4min before 1753265019, 7.023e+08 in the 4min after
metric ts-route-service_cpu: mean 0.1041 in the 4min before 1753265019, 0.02188 in the 4min after
metric ts-route-service_mem: mean 8.173e+08 in the 4min before 1753265019, 8.272e+08 in the 4min after
metric ts-seat-service_cpu: mean 0.415 in the 4min before 1753265019, 0.02675 in the 4min after
metric ts-seat-service_mem: mean 7.514e+08 in the 4min before 1753265019, 7.607e+08 in the 4min after
metric ts-security-service_cpu: mean 0.03541 in the 4min before 1753265019, 0.006486 in the 4min after
metric ts-security-service_mem: mean 7.825e+08 in the 4min before 1753265019, 7.868e+08 in the 4min after
metric ts-admin-order-service_mem: mean 6.599e+08 in the 4min before 1753265019, 6.6e+08 in the 4min after
metric ts-station-food-service_cpu: mean 0.01685 in the 4min before 1753265019, 0.006677 in the 4min after
metric ts-station-food-service_mem: mean 7.885e+08 in the 4min before 1753265019, 7.937e+08 in the 4min after
metric ts-station-service_cpu: mean 0.06278 in the 4min before 1753265019, 0.009851 in the 4min after
metric ts-station-service_mem: mean 7.899e+08 in the 4min before 1753265019, 8.02e+08 in the 4min after
metric ts-ticket-office-service_cpu: mean 4.275e-06 in the 4min before 1753265019, 4.416e-06 in the 4min after
metric ts-ticket-office-service_mem: mean 9.213e+07 in the 4min before 1753265019, 9.214e+07 in the 4min after
metric ts-train-food-service_cpu: mean 0.06356 in the 4min before 1753265019, 0.006957 in the 4min after
metric ts-train-food-service_mem: mean 7.774e+08 in the 4min before 1753265019, 7.879e+08 in the 4min after
metric ts-train-service_cpu: mean 0.1025 in the 4min before 1753265019, 0.009257 in the 4min after
metric ts-train-service_mem: mean 8.184e+08 in the 4min before 1753265019, 8.307e+08 in the 4min after
metric ts-admin-route-service_cpu: mean 0.004822 in the 4min before 1753265019, 0.00447 in the 4min after
metric ts-travel-plan-service_cpu: mean 0.1094 in the 4min before 1753265019, 0.2347 in the 4min after
metric ts-travel-plan-service_mem: mean 7.338e+08 in the 4min before 1753265019, 7.592e+08 in the 4min after
metric ts-travel-service_cpu: mean 0.1735 in the 4min before 1753265019, 0.02013 in the 4min after
metric ts-travel-service_mem: mean 8.32e+08 in the 4min before 1753265019, 8.443e+08 in the 4min after
metric ts-travel2-service_cpu: mean 0.1662 in the 4min before 1753265019, 0.01467 in the 4min after
metric ts-travel2-service_mem: mean 8.205e+08 in the 4min before 1753265019, 8.325e+08 in the 4min after
metric ts-ui-dashboard_cpu: mean 0.03066 in the 4min before 1753265019, 0.006574 in the 4min after
metric ts-ui-dashboard_mem: mean 3.408e+07 in the 4min before 1753265019, 3.251e+07 in the 4min after
metric ts-user-service_cpu: mean 0.06912 in the 4min before 1753265019, 0.01918 in the 4min after
metric ts-user-service_mem: mean 7.936e+08 in the 4min before 1753265019, 8.009e+08 in the 4min after
metric ts-admin-route-service_mem: mean 6.866e+08 in the 4min before 1753265019, 6.866e+08 in the 4min after
metric ts-verification-code-service_cpu: mean 0.09215 in the 4min before 1753265019, 0.01703 in the 4min after
metric ts-verification-code-service_mem: mean 7.051e+08 in the 4min before 1753265019, 7.071e+08 in the 4min after
metric ts-voucher-service_cpu: mean 0.0004402 in the 4min before 1753265019, 0.000401 in the 4min after
metric ts-voucher-service_mem: mean 4.139e+07 in the 4min before 1753265019, 4.139e+07 in the 4min after
metric ts-wait-order-service_cpu: mean 0.005011 in the 4min before 1753265019, 0.004386 in the 4min after
metric ts-wait-order-service_mem: mean 7.378e+08 in the 4min before 1753265019, 7.378e+08 in the 4min after
metric ts-assurance-service_workload: mean 0.6083 in the 4min before 1753265019, 0.04185 in the 4min after
metric ts-assurance-service_error: mean 0 in the 4min before 1753265019, 0 in the 4min after
metric ts-assurance-service_latency-50: mean 0.004219 in the 4min before 1753265019, 0.003532 in the 4min after
metric ts-assurance-service_latency-90: mean 0.01232 in the 4min before 1753265019, 0.009343 in the 4min after
call [ts-assurance-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000843 s before, 0.00063 s after
call [ts-auth-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000929 s before, 0.000882 s after
call [ts-auth-service -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.00578 s before, 0.00687 s after
call [ts-basic-service -> ts-price-service] 0.0% failing before, 0.0% after; 90% finished within 0.0116 s before, 0.0104 s after
call [ts-basic-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00999 s before, 0.00895 s after
call [ts-basic-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00808 s before, 0.00689 s after
call [ts-basic-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00876 s before, 0.00793 s after
call [ts-cancel-service -> ts-inside-payment-service] 0.0% failing before, 0.0% after; 90% finished within 0.0171 s before, 0.0133 s after
call [ts-cancel-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00951 s before, 0.0072 s after
call [ts-cancel-service -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.01 s before, 0.00686 s after
call [ts-config-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000882 s before, 0.00069 s after
call [ts-consign-price-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00106 s before, 0.000694 s after
call [ts-consign-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00108 s before, 0.000851 s after
call [ts-consign-service -> ts-consign-price-service] 0.0% failing before, 0.0% after; 90% finished within 0.0203 s before, 0.0145 s after
call [ts-contacts-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000934 s before, 0.000707 s after
call [ts-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000774 s before, 0.000767 s after
call [ts-food-service -> ts-station-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.0247 s before, 0.0146 s after
call [ts-food-service -> ts-train-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.0112 s before, 0.0117 s after
call [ts-food-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0198 s before, 0.0185 s after
call [ts-inside-payment-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000982 s before, 0.000546 s after
call [ts-inside-payment-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.0124 s before, 0.00814 s after
call [ts-inside-payment-service -> ts-payment-service] 0.0% failing before, 0.0% after; 90% finished within 0.0499 s before, 0.0154 s after
call [ts-order-other-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00092 s before, 0.000762 s after
call [ts-order-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00105 s before, 0.000949 s after
call [ts-payment-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00138 s before, 0.000486 s after
call [ts-preserve-service -> ts-assurance-service] 0.0% failing before, 0.0% after; 90% finished within 0.0258 s before, 0.0114 s after
call [ts-preserve-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0721 s before, 0.0357 s after
call [ts-preserve-service -> ts-contacts-service] 0.0% failing before, 0.0% after; 90% finished within 0.017 s before, 0.0111 s after
call [ts-preserve-service -> ts-food-service] 0.0% failing before, 0.0% after; 90% finished within 1.23 s before, 1.16 s after
call [ts-preserve-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.012 s before, 0.00881 s after
call [ts-preserve-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.0281 s before, 0.0138 s after
call [ts-preserve-service -> ts-security-service] 0.0% failing before, 0.0% after; 90% finished within 0.0562 s before, 0.0325 s after
call [ts-preserve-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.204 s before, 0.0869 s after
call [ts-preserve-service -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.0167 s before, 0.00712 s after
call [ts-price-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000964 s before, 0.000716 s after
call [ts-route-plan-service -> ts-route-service] 135 requests before, none after
call [ts-route-plan-service -> ts-travel-service] 321 requests before, none after
call [ts-route-plan-service -> ts-travel2-service] 286 requests before, none after
call [ts-route-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000276 s before, 0.000231 s after
call [ts-seat-service -> ts-config-service] 0.0% failing before, 0.0% after; 90% finished within 0.00687 s before, 0.00604 s after
call [ts-seat-service -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00878 s before, 0.00821 s after
call [ts-seat-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00895 s before, 0.00675 s after
call [ts-security-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.00065 s before, 0.000425 s after
call [ts-security-service -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00883 s before, 0.00778 s after
call [ts-security-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.0105 s before, 0.00933 s after
call [ts-station-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000627 s before, 0.000481 s after
call [ts-station-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000687 s before, 0.000564 s after
call [ts-train-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000904 s before, 0.000616 s after
call [ts-train-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000938 s before, 0.000827 s after
call [ts-travel-plan-service -> ts-route-plan-service] 142 requests before, none after
call [ts-travel-plan-service -> ts-seat-service] 644 requests before, none after
call [ts-travel-plan-service -> ts-train-service] 322 requests before, none after
call [ts-travel-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000636 s before, 0.000508 s after
call [ts-travel-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0789 s before, 0.0461 s after
call [ts-travel-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00693 s before, 0.00865 s after
call [ts-travel-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.0368 s before, 0.0184 s after
call [ts-travel2-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000895 s before, 0.000565 s after
call [ts-travel2-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.08 s before, 0.0464 s after
call [ts-travel2-service -> ts-route-service] 95 requests before, none after
call [ts-travel2-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.0462 s before, 0.0257 s after
call [ts-ui-dashboard -> ts-assurance-service] 0.0% failing before, 0.0% after; 90% finished within 0.00859 s before, 1.01 s after
call [ts-ui-dashboard -> ts-auth-service] 0.0% failing before, 0.0% after; 90% finished within 0.108 s before, 0.0986 s after
call [ts-ui-dashboard -> ts-cancel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0677 s before, 0.0211 s after
call [ts-ui-dashboard -> ts-consign-service] 0.0% failing before, 0.0% after; 90% finished within 0.0358 s before, 0.0353 s after
call [ts-ui-dashboard -> ts-contacts-service] 0.0% failing before, 0.0% after; 90% finished within 0.0114 s before, 0.00954 s after
call [ts-ui-dashboard -> ts-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.0721 s before, 0.0484 s after
call [ts-ui-dashboard -> ts-inside-payment-service] 0.0% failing before, 0.0% after; 90% finished within 0.113 s before, 0.0517 s after
call [ts-ui-dashboard -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00957 s before, 0.0078 s after
call [ts-ui-dashboard -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00916 s before, 0.00759 s after
call [ts-ui-dashboard -> ts-preserve-service] 0.0% failing before, 0.0% after; 90% finished within 1.58 s before, 1.36 s after
call [ts-ui-dashboard -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0127 s before, 0.0105 s after
call [ts-ui-dashboard -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.0106 s before, 0.00895 s after
call [ts-ui-dashboard -> ts-travel-plan-service] 0.0% failing before, 82.7% after; 90% finished within 1.19 s before, 3.82 s after
call [ts-ui-dashboard -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.31 s before, 0.17 s after
call [ts-ui-dashboard -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.298 s before, 0.136 s after
call [ts-ui-dashboard -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.00828 s before, 0.00684 s after
call [ts-ui-dashboard -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.0066 s before, 0.00534 s after
call [ts-user-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000923 s before, 0.000754 s after
```

## Try 1

**monitoring agent** at 02:53:55: 1.94 s, 14883 tokens in (0 cached), 327 out, $0.00243, status 200, stop

```json
{"finding": "The failure is isolated to ts-travel-plan-service. Call ts-ui-dashboard -> ts-travel-plan-service went from 0.0% failing to 82.7% failing, and 90th percentile latency from 1.19 s to 3.82 s, matching the user-reported symptoms (83.7%/82.9%/81.4% failures and ~3.8 s). ts-travel-plan-service logs show 0 before / 1940 after SEVERE 'IllegalArgumentException: URI is not absolute' at 1753265019, and its error metric rose from 0 to 1 while workload rose from 0.5916 to 8.119 and CPU from 0.1094 to 0.2347. Downstream calls from ts-travel-plan-service to ts-route-plan-service (142 requests), ts-seat-service (644), and ts-train-service (322) stopped entirely after the onset, and ts-route-plan-service workload dropped to 0, indicating the failure occurs before/at outbound call construction (malformed/absent service URI) rather than in a downstream service. All other service-to-service calls, mysql, and rabbitmq show 0.0% failing and unchanged or improved latency; no CPU, memory, or error anomalies elsewhere. Note: overall traffic across services dropped after 1753265019 (e.g., ts-ui-dashboard workload 20.81 -> 2.875), consistent with requests failing fast at ts-travel-plan-service.", "confidence": 0.93}
```

**security agent** at 02:53:55: 1.94 s, 14877 tokens in (0 cached), 326 out, $0.00243, status 200, stop

```json
{"finding": "No authentication, permission, or credential abuse is evident. ts-auth-service shows no errors (error metric mean 0 before and after) and its latency is essentially unchanged (latency-90 0.1045 s before vs 0.09627 s after), with successful getToken log lines dropping from 787 to 98 only in line with the overall traffic decline (workload 3.287 to 0.4017). ts-verification-code-service likewise shows no errors and unchanged latency (latency-90 0.003009 s before vs 0.002727 s after); its 'Code not found'/'Cookie not found' warnings are pre-existing background noise (1578 before, 192 after, proportional to the traffic drop). ts-security-service check calls show 0.0% failures and faster latency after (latency-90 0.04829 s to 0.02781 s). All service-to-mysql and service-to-service calls report 0.0% failing before and after, and no credential, token, or permission-related error appears in the logs. The observed symptom is isolated to ts-ui-dashboard -> ts-travel-plan-service (0.0% failing before, 82.7% after; latency-90 1.19 s to 3.82 s) with ts-travel-plan-service SEVERE 'URI is not absolute' exceptions (0 before, 1940 after), which is a configuration/URI-handling failure rather than an authentication or authorization issue.", "confidence": 0.9}
```

**logs agent** at 02:53:55: 2.51 s, 14882 tokens in (0 cached), 447 out, $0.00250, status 200, stop

```json
{"finding": "The log evidence points to ts-travel-plan-service as the source of the failure. At 1753265019 it emitted 1940 SEVERE lines (0 before) with 'Servlet.service() ... threw exception [Request processing failed; nested exception is java.lang.IllegalArgumentException: URI is not absolute]'. Its workload metric rose from 0.5916 to 8.119 while error went 0 to 1, and its INFO [getCheapest][Search Cheapest] lines increased from 48 before to 724 after. Consistent with this, all downstream calls from ts-travel-plan-service dropped to none after the onset: ts-travel-plan-service -> ts-route-plan-service (142 before, none after), -> ts-seat-service (644 before, none after), -> ts-train-service (322 before, none after); and ts-route-plan-service calls also stopped (-> ts-route-service 135 before, none after; -> ts-travel-service 321 before, none after; -> ts-travel2-service 286 before, none after). The user-facing path confirms the impact: call [ts-ui-dashboard -> ts-travel-plan-service] went from 0.0% failing before to 82.7% after, with 90% latency 1.19 s before vs 3.82 s after; ts-ui-dashboard ERROR lines for /api/v1/travelplanservice/travelPlan/quickest (0 before, 56 after at 1753265023; 0 before, 18 after at 1753265029) and /api/v1/travelplanservice/travelPlan/minStation (0 before, 27 after at 1753265048). Other services show reduced traffic rather than errors (e.g. ts-auth-service_error, ts-basic-service_error, ts-order-service_error remain 0), and unrelated warning/error lines such as ts-delivery-service and ts-notification-service 'Failed to check/redeclare auto-delete queue(s)' are unchanged at 33 before / 33 after, so they are not the cause.", "confidence": 0.93}
```

**topology agent** at 02:53:55: 2.54 s, 15623 tokens in (0 cached), 441 out, $0.00261, status 200, stop

```json
{"finding": "The only failing dependency edge is ts-ui-dashboard -> ts-travel-plan-service: 0.0% failing before vs 82.7% after, with p90 rising from 1.19 s to 3.82 s — matching the user-visible symptoms on ts-ui-dashboard (83.7%/82.9%/81.4% failing, p90 3.82/3.75/3.83 s). All of ts-travel-plan-service's own downstream calls (to ts-route-plan-service, ts-seat-service, ts-train-service, and transitively ts-route-service, ts-travel-service, ts-travel2-service) show traffic dropping to zero after 1753265019 (e.g. ts-travel-plan-service -> ts-seat-service 644 requests before, none after; -> ts-route-plan-service 142 before, none after; -> ts-train-service 322 before, none after; ts-route-plan-service -> ts-travel-service 321 before, none after), indicating the failure occurs at/in ts-travel-plan-service before it can fan out, not in its callees. Consistent with this, ts-travel-plan-service emits 1940 SEVERE 'URI is not absolute' dispatcherServlet exceptions after the onset (0 before), its error rate goes 0 -> 1 and workload 0.5916 -> 8.119, and ts-ui-dashboard logs 56+27+18 errors on /api/v1/travelplanservice/travelPlan/quickest and /minStation (0 before). ts-ui-dashboard -> ts-assurance-service also worsened (p90 0.00859 s -> 1.01 s) but with 0.0% failing, so it is a secondary latency effect rather than the failing edge. Other edges are unchanged or improved; ts-travel-service and ts-travel2-service calls to ts-ui-dashboard actually got faster (0.31 s -> 0.17 s, 0.298 s -> 0.136 s).", "confidence": 0.87}
```

**deployments agent** at 02:53:55: 3.0 s, 14883 tokens in (0 cached), 555 out, $0.00257, status 200, stop

```json
{"finding": "Deployment-state evidence points at ts-travel-plan-service as the only service with a clear restart/availability change. Its log shows a new SEVERE error with 0 lines before and 1940 after: 'Servlet.service() ... java.lang.IllegalArgumentException: URI is not absolute' starting at 1753265019. Its workload jumps from mean 0.5916 to 8.119, error from 0 to 1, CPU from 0.1094 to 0.2347, and memory from 7.338e+08 to 7.592e+08. Downstream call data shows all of its outbound calls stopped after the incident: ts-travel-plan-service -> ts-route-plan-service (142 requests before, none after), -> ts-seat-service (644 before, none after), -> ts-train-service (322 before, none after). Correspondingly ts-route-plan-service workload drops 0.5916 -> 0, and its calls to ts-route-service (135->none), ts-travel-service (321->none), ts-travel2-service (286->none) stop. The user-facing call ts-ui-dashboard -> ts-travel-plan-service goes 0.0% failing to 82.7% failing and p90 1.19 s -> 3.82 s, matching the reported symptom; ts-ui-dashboard error rises 0 -> 0.1601 and p90 0.1066 -> 3.546. Also notable: ts-ui-dashboard -> ts-assurance-service p90 rises 0.00859 s -> 1.01 s, and ts-assurance-service logs drop 105 before -> 8 after. RabbitMQ-related restarts/errors appear in ts-delivery-service (Restarting Consumer at 1753265065, 0 before/1 after) and ts-notification-service (Restarting Consumer at 1753265052, 0 before/1 after), both with 33 'Failed to check/redeclare auto-delete queue(s)' before and 33 after, plus ts-food-service AmqpIOException 'send delivery info to mq error' (41 before, 2 after); these look like pre-existing/ongoing MQ issues rather than the trigger, since their error counts are unchanged. No other service shows missing readings or a clear restart at 1753265019; most service workloads drop sharply after the incident as traffic stalls. The strongest deployment-level signal is ts-travel-plan-service failing at 1753265019 with an unhandled URI-not-absolute exception and losing its downstream connections.", "confidence": 0.78}
```

**main agent** at 02:53:58: 2.57 s, 2919 tokens in (256 cached), 577 out, $0.00075, status 200, stop

```json
{"title": "ts-travel-plan-service URI misconfiguration breaks travel plan requests", "summary": "At 1753265019 ts-travel-plan-service began throwing SEVERE IllegalArgumentException 'URI is not absolute' on every request, causing its outbound calls to ts-route-plan-service, ts-seat-service and ts-train-service to stop entirely. The user-facing call ts-ui-dashboard -> ts-travel-plan-service went from 0.0% failing to 82.7% failing with p90 latency 1.19 s -> 3.82 s, matching the reported symptoms on all three dashboard pages.", "cause": "Root cause is a fault in ts-travel-plan-service itself. Its logs show 0 SEVERE lines before and 1940 after 1753265019, all 'Servlet.service() ... Request processing failed; nested exception is java.lang.IllegalArgumentException: URI is not absolute', while its error metric rose 0 -> 1, workload 0.5916 -> 8.119, CPU 0.1094 -> 0.2347 and memory 7.338e+08 -> 7.592e+08. All of its outbound calls ceased after the onset: ts-travel-plan-service -> ts-route-plan-service (142 before, none after), -> ts-seat-service (644 before, none after), -> ts-train-service (322 before, none after), and ts-route-plan-service workload fell to 0 with its calls to ts-route-service (135), ts-travel-service (321) and ts-travel2-service (286) also stopping. This shows the request fails while constructing the outbound service URI, before any downstream call, so no downstream service is at fault. The edge ts-ui-dashboard -> ts-travel-plan-service went from 0.0% failing to 82.7% failing with p90 1.19 s -> 3.82 s, and ts-ui-dashboard logged errors on /api/v1/travelplanservice/travelPlan/quickest (0 before, 56 + 18 after) and /minStation (0 before, 27 after). All other service-to-service calls, mysql, rabbitmq, and ts-auth-service/ts-verification-code-service/ts-security-service show 0.0% failing and no credential or permission anomalies; the RabbitMQ 'Failed to check/redeclare auto-delete queue(s)' lines are unchanged at 33 before / 33 after and are pre-existing noise.", "root_causes": [{"service": "ts-travel-plan-service", "fault_type": "code_error"}], "propagation": [{"from": "ts-travel-plan-service", "to": "ts-ui-dashboard"}]}
```

## Try 2

**security agent** at 02:54:03: 2.2 s, 14877 tokens in (14720 cached), 321 out, $0.00026, status 200, stop

```json
{"finding": "No evidence of an authentication, authorization, or credential problem. ts-auth-service shows 0.0% failing calls before and after, stable latency (90th percentile 0.1045 s before vs 0.09627 s after), and zero errors; its workload drop (3.287 to 0.4017) matches the overall traffic drop across the system. ts-verification-code-service also has 0.0% failing calls and stable latency, and its 'Code not found'/'Cookie not found' warnings appear at the same rate before and after (1578 before, 192 after). ts-security-service shows 0.0% failing calls with improved latency (90th percentile 0.04829 s to 0.02781 s). Permission- and credential-related calls (ts-auth-service -> mysql, ts-auth-service -> ts-verification-code-service, ts-ui-dashboard -> ts-auth-service, ts-ui-dashboard -> ts-verification-code-service, ts-security-service -> mysql) all show 0.0% failure before and after. The observed incident is instead a functional failure in ts-travel-plan-service, which logs 1940 SEVERE 'URI is not absolute' exceptions after 1753265019 and whose calls to ts-route-plan-service, ts-seat-service, and ts-train-service drop to zero, producing 82.7% failing ts-ui-dashboard -> ts-travel-plan-service calls. Nothing in the access-control area explains the incident.", "confidence": 0.9}
```

**deployments agent** at 02:54:03: 2.29 s, 14883 tokens in (14720 cached), 323 out, $0.00026, status 200, stop

```json
{"finding": "Deployment-state evidence points to ts-travel-plan-service as the failing component. Its error metric rises from 0 to 1, workload jumps from mean 0.5916 to 8.119, and latency-90 collapses from 1.094 s to 0.004581 s while it emits 1940 SEVERE 'URI is not absolute' exceptions after 1753265019 (0 before) — a fast-fail pattern, not a slow-down. All three outbound dependencies of ts-travel-plan-service stop being called after the onset (ts-route-plan-service: 142 requests before, none after; ts-seat-service: 644 before, none after; ts-train-service: 322 before, none after), and ts-route-plan-service workload drops to 0, consistent with ts-travel-plan-service failing before reaching them. ts-ui-dashboard -> ts-travel-plan-service is 0.0% failing before, 82.7% after, with 90th percentile going from 1.19 s to 3.82 s, matching the user-reported 83.7%/82.9%/81.4% failures. No restarts, readiness failures, or missing readings are evidenced for any service in the supplied data; the only consumer-restart log lines are ts-delivery-service and ts-notification-service (RabbitMQ 'Failed to check/redeclare auto-delete queue(s)' 33 before, 33 after — unchanged, so not the trigger).", "confidence": 0.82}
```

**topology agent** at 02:54:03: 2.35 s, 15623 tokens in (15488 cached), 415 out, $0.00032, status 200, stop

```json
{"finding": "Topology-wise, the only edge whose behavior changed dramatically is ts-ui-dashboard -> ts-travel-plan-service: 0.0% failing before vs 82.7% after, and 90th percentile 1.19 s before vs 3.82 s after. This matches the user-reported page failures (83.7%/82.9%/81.4%) and latency (~3.8 s), and the ts-travel-plan-service metrics confirm it is the epicenter: workload 0.5916 -> 8.119, error 0 -> 1, latency-90 1.094 s -> 0.004581 s (fast failures). Its logs show a new exception, 'java.lang.IllegalArgumentException: URI is not absolute' (0 before, 1940 after), and its downstream edges all went dark: ts-travel-plan-service -> ts-route-plan-service (142 requests before, none after), -> ts-seat-service (644 before, none after), -> ts-train-service (322 before, none after). Consistently, ts-route-plan-service workload 0.5916 -> 0 and its outbound calls ts-route-plan-service -> ts-route-service (135 before, none after), -> ts-travel-service (321 before, none after), -> ts-travel2-service (286 before, none after) stopped; ts-travel2-service -> ts-route-service (95 before, none after) also stopped. All other edges, including ts-ui-dashboard -> ts-travel-service and ts-ui-dashboard -> ts-travel2-service (0% failing, faster after), are healthy, and no other service shows a failing edge. Conclusion: the failure is localized at ts-travel-plan-service, which is failing to make its downstream calls (URI not absolute), not in its dependencies; the downstream callers (ts-route-plan-service and its children) simply receive no traffic as a consequence.", "confidence": 0.92}
```

**monitoring agent** at 02:54:03: 2.89 s, 14883 tokens in (14720 cached), 402 out, $0.00031, status 200, stop

```json
{"finding": "The ts-travel-plan-service is the clear fault origin. Its error metric rises from 0 in the 4min before 1753265019 to 1 in the 4min after, and its logs show 1,940 SEVERE 'URI is not absolute' servlet exceptions after the incident start versus 0 before, while its workload jumps from mean 0.5916 to 8.119 and CPU from 0.1094 to 0.2347. Its outbound calls to ts-route-plan-service, ts-seat-service and ts-train-service drop from 142/644/322 requests before to none after, consistent with requests failing before completing downstream calls. The symptom propagates to ts-ui-dashboard: call ts-ui-dashboard -> ts-travel-plan-service goes from 0.0% failing to 82.7% failing, and 90th-percentile latency from 1.19 s to 3.82 s, matching the reported page failures (81.4%-83.7%) and tail latencies (3.75-3.83 s). ts-ui-dashboard_error rises from 0 to 0.1601, ts-ui-dashboard_latency-90 from 0.1066 to 3.546, and its logs show 56/27/18 ERROR lines for /api/v1/travelplanservice/travelPlan/quickest and /minStation versus 0 before. Other services show no error increase (all *_error remain 0) and their workloads and latencies generally fall after 1753265019, indicating they are victims of reduced traffic rather than causes. Note also that ts-ui-dashboard -> ts-assurance-service latency-90 rises from 0.00859 s to 1.01 s with 0% failure, a secondary anomaly worth checking but not the primary failure path.", "confidence": 0.9}
```

**logs agent** at 02:54:03: 4.06 s, 14882 tokens in (14720 cached), 386 out, $0.00030, status 200, stop

```json
{"finding": "ts-travel-plan-service shows the clearest log anomaly: SEVERE dispatcherServlet exception 'java.lang.IllegalArgumentException: URI is not absolute' went from 0 similar lines before 1753265019 to 1940 after, while its INFO getCheapest lines rose from 48 before to 724 after. Its workload rose from mean 0.5916 to 8.119 and error from 0 to 1, and calls from ts-travel-plan-service to ts-route-plan-service (142 before, none after), ts-seat-service (644 before, none after), ts-train-service (322 before, none after) all stopped, matching ts-ui-dashboard -> ts-travel-plan-service call failure of 0.0% before vs 82.7% after and latency-90 1.19 s before vs 3.82 s after. The ts-ui-dashboard ERROR access-log lines for /api/v1/travelplanservice/travelPlan/quickest (0 before, 56 after) and /minStation (0 before, 27 after) corroborate the failing travel-plan path. Elsewhere, ts-delivery-service and ts-notification-service show 'Restarting Consumer' (0 before, 1 after) and persistent 'Failed to check/redeclare auto-delete queue(s)' (33 before, 33 after), and ts-food-service logs 'send delivery info to mq error ... AmqpIOException' (41 before, 2 after) and 'Get the Get Food Request Failed!' (175 before, 13 after), indicating RabbitMQ-related trouble but not the primary failure path. ts-route-plan-service workload dropped to 0 after, consistent with no longer being called. Most other services show normal, reduced log volume with 0% call failures.", "confidence": 0.85}
```

**main agent** at 02:54:07: 2.42 s, 2670 tokens in (256 cached), 520 out, $0.00067, status 200, stop

```json
{"title": "ts-travel-plan-service code fault caused travel-plan request failures", "summary": "At 1753265019, ts-travel-plan-service began throwing 1,940 SEVERE 'URI is not absolute' exceptions and returning fast failures for its travel-plan endpoints, while no longer calling its downstream dependencies. Users of ts-ui-dashboard saw 81.4%-83.7% of requests fail with 90th-percentile latency rising from ~1.0-1.4 s to ~3.8 s. All other services remained error-free and merely received less traffic as a consequence.", "cause": "The root cause is a code error in ts-travel-plan-service. Evidence: its error metric rises from 0 to 1, workload jumps from mean 0.5916 to 8.119, CPU from 0.1094 to 0.2347, and its logs show 1,940 SEVERE 'URI is not absolute' servlet exceptions after 1753265019 versus 0 before. Its latency-90 collapses from 1.094 s to 0.004581 s, indicating fast failure rather than slowness. All three of its outbound dependencies stop being called: ts-travel-plan-service -> ts-route-plan-service (142 requests before, none after), -> ts-seat-service (644 before, none after), and -> ts-train-service (322 before, none after), meaning requests fail before completing downstream calls. The edge ts-ui-dashboard -> ts-travel-plan-service goes from 0.0% failing to 82.7% failing with latency-90 rising from 1.19 s to 3.82 s, matching the user-reported page failures (83.7%/82.9%/81.4%) and tail latencies (3.75-3.83 s). ts-ui-dashboard logs 56 and 27 ERROR lines for /api/v1/travelplanservice/travelPlan/quickest and /minStation versus 0 before. No other service shows an error increase; all other *_error metrics remain 0, and downstream services such as ts-route-plan-service (workload 0.5916 -> 0) simply receive no traffic.", "root_causes": [{"service": "ts-travel-plan-service", "fault_type": "code_error"}], "propagation": [{"from": "ts-travel-plan-service", "to": "ts-ui-dashboard"}]}
```

## Try 3

**security agent** at 02:54:11: 1.92 s, 14877 tokens in (14720 cached), 302 out, $0.00025, status 200, stop

```json
{"finding": "In the access/authentication area, the evidence shows no authentication or permission failure as the cause. ts-auth-service shows 0.0% failing before and after, normal latency (90% within 0.1045 s before, 0.09627 s after), and ts-ui-dashboard -> ts-auth-service calls remain healthy (0.0% failing, 90% within 0.108 s before vs 0.0986 s after). ts-verification-code-service shows no errors (0.0% failing before and after) and only pre-existing WARN patterns (1578 before, 192 after). ts-user-service and ts-security-service also show 0.0% failing and low latency. No credential, token, or permission-related errors appear. One notable access-adjacent signal: ts-travel-plan-service throws 'java.lang.IllegalArgumentException: URI is not absolute' (0 before, 1940 after), with 82.7% failing calls from ts-ui-dashboard -> ts-travel-plan-service and zero outbound calls to ts-route-plan-service, ts-seat-service, ts-train-service after the incident. This is a malformed/absent downstream URI in ts-travel-plan-service configuration rather than an authentication or authorization failure; it should be handled by the service/config owner, but nothing in my area (authentication, permissions, credentials) explains the incident.", "confidence": 0.78}
```

**topology agent** at 02:54:11: 2.05 s, 15623 tokens in (15488 cached), 339 out, $0.00027, status 200, stop

```json
{"finding": "The failing path is ts-ui-dashboard -> ts-travel-plan-service: that call goes from 0.0% failing before to 82.7% failing after, with p90 lat rising from 1.19 s to 3.82 s, matching the user-visible symptom (dashboard p90 0.1066 s -> 3.546 s, error 0 -> 0.1601). ts-travel-plan-service itself is the origin: its workload rises 0.5916 -> 8.119, error 0 -> 1, and its log shows 1940 SEVERE 'URI is not absolute' dispatcherServlet exceptions (0 before) starting at 1753265019. Its downstream dependencies all stop being called after the incident: ts-travel-plan-service -> ts-route-plan-service (142 requests before, none after), -> ts-seat-service (644 before, none after), -> ts-train-service (322 before, none after); correspondingly ts-route-plan-service workload drops 0.5916 -> 0 and its calls to ts-route-service (135), ts-travel-service (321) and ts-travel2-service (286) vanish, and ts-travel2-service -> ts-route-service also goes 95 -> none. No other call in the topology shows new failures; all other measured links stay at 0.0% failing with reduced latency, so the failure is localized to ts-travel-plan-service and the dashboard call into it, not to mysql, rabbitmq, or the travel/route/seat services.", "confidence": 0.88}
```

**deployments agent** at 02:54:11: 2.1 s, 14883 tokens in (14720 cached), 370 out, $0.00029, status 200, stop

```json
{"finding": "Deployment/state evidence: no restarts or readiness failures are reported for any service; all services have CPU/mem readings both before and after 1753265019, with no missing metric families. The only restart-like log lines are consumer reconnects, not service restarts: ts-delivery-service 'Restarting Consumer@44ace45 ... local queue size=0' (0 before, 1 after, at 1753265065) and ts-notification-service 'Restarting Consumer@4d29af2 ... local queue size=0' (0 before, 1 after, at 1753265052), accompanied by pre-existing 'Failed to check/redeclare auto-delete queue(s).' ERROR lines (33 before, 33 after) in both services — i.e. AMQP reconnection noise, not a deployment change. Workload collapses broadly after 1753265019 (e.g. ts-ui-dashboard_workload 20.81 -> 2.875, ts-seat-service 9.053 -> 0.4352, ts-order-service 8.403 -> 0.5147, ts-travel-plan-service 0.5916 -> 8.119) which is consistent with requests failing fast rather than with restarts. No service shows a readiness/health or restart signature that would explain the incident; the deployment state itself shows nothing of note, and the fault appears to be a running-code/config issue in ts-travel-plan-service (SEVERE 'URI is not absolute' 0 before, 1940 after at 1753265019; ts-ui-dashboard -> ts-travel-plan-service 0.0% failing before, 82.7% after).", "confidence": 0.7}
```

**monitoring agent** at 02:54:11: 2.63 s, 14883 tokens in (14720 cached), 340 out, $0.00027, status 200, stop

```json
{"finding": "The failure and latency spike is localized to ts-travel-plan-service and its calls from ts-ui-dashboard. The call ts-ui-dashboard -> ts-travel-plan-service went from 0.0% failing before to 82.7% after, with p90 latency rising from 1.19 s to 3.82 s. ts-travel-plan-service logs show 0 before and 1940 after SEVERE 'java.lang.IllegalArgumentException: URI is not absolute' errors, while its error metric rose from 0 to 1 and workload from 0.5916 to 8.119. Its downstream calls to ts-route-plan-service, ts-seat-service and ts-train-service all stopped after the onset (142, 644 and 322 requests before, none after), and ts-route-plan-service calls to ts-route-service, ts-travel-service and ts-travel2-service also stopped. Other services show no error increase and generally lower workload/latency after the onset, though ts-ui-dashboard error metric rose from 0 to 0.1601 and its p90 latency rose from 0.1066 s to 3.546 s, consistent with propagating the ts-travel-plan-service failures. CPU and memory show no saturation or sharp resource anomaly; most service CPU and workload dropped after 1753265019, while ts-travel-plan-service CPU rose from 0.1094 to 0.2347. This points to ts-travel-plan-service as the failing component, with a malformed/absent downstream URI as the immediate error signature.", "confidence": 0.93}
```

**logs agent** at 02:54:11: 2.93 s, 14882 tokens in (14720 cached), 478 out, $0.00036, status 200, stop

```json
{"finding": "The logs point to ts-travel-plan-service as the failing component. From 1753265019 onward it emits 1,940 SEVERE lines (0 before) of 'Servlet.service() for servlet [dispatcherServlet] ... java.lang.IllegalArgumentException: URI is not absolute', i.e. a malformed/unconfigured downstream base URL. Its traffic profile inverts: ts-travel-plan-service_workload rises from mean 0.5916 to 8.119 while its error metric goes 0 -> 1 and its own latency-50/90 drops from 0.4212/1.094 s to 0.003444/0.004581 s (fast failures rather than slow ones). Consistent with this, its outbound call edges show '142 requests before, none after' to ts-route-plan-service, '644 before, none after' to ts-seat-service and '322 before, none after' to ts-train-service, and ts-route-plan-service_workload falls to 0 while ts-route-plan-service's own calls to ts-route-service/ts-travel-service/ts-travel2-service (135/321/286 before) stop entirely. The user-facing symptom is concentrated on the edge ts-ui-dashboard -> ts-travel-plan-service: 0.0% failing before, 82.7% after; 90% within 1.19 s before, 3.82 s after, matching the reported page failures (83.7%/82.9%/81.4%) and latency (3.82/3.75/3.83 s). ts-ui-dashboard ERROR lines (0 before, 56/27/18 after) are all on /api/v1/travelplanservice/travelPlan/quickest and /minStation. Other services show only reduced traffic (e.g. ts-config-service 2069 -> 96, ts-auth-service 787 -> 98, ts-order-service 8.403 -> 0.5147) with 0.0% call failures and no latency degradation; the rabbitmq-related ERROR lines in ts-delivery-service and ts-notification-service are unchanged (33 before, 33 after) and are background noise.", "confidence": 0.87}
```

**main agent** at 02:54:14: 2.49 s, 2652 tokens in (256 cached), 431 out, $0.00062, status 200, stop

```json
{"title": "ts-travel-plan-service malformed URI causes dashboard failures", "summary": "Starting at 1753265019, ts-travel-plan-service began throwing 1,940 SEVERE 'java.lang.IllegalArgumentException: URI is not absolute' exceptions, failing 82.7% of calls from ts-ui-dashboard and cutting off all its downstream calls. Users of ts-ui-dashboard saw 81-84% of requests fail and p90 latency rise from roughly 1 s to about 3.8 s across all three pages.", "cause": "The root cause is in ts-travel-plan-service: its outbound destination URI was malformed or unconfigured, so its dispatcherServlet threw 1,940 SEVERE 'java.lang.IllegalArgumentException: URI is not absolute' errors after 1753265019 versus 0 before. This is evidenced by ts-travel-plan-service error metric rising 0 -> 1, workload rising 0.5916 -> 8.119 (fast failures, own p90 dropping 1.094 s -> 0.004581 s), and all outbound edges stopping: ts-travel-plan-service -> ts-route-plan-service 142 requests before, none after; -> ts-seat-service 644 before, none after; -> ts-train-service 322 before, none after. Consequently ts-route-plan-service workload fell 0.5916 -> 0 and its calls to ts-route-service (135), ts-travel-service (321) and ts-travel2-service (286) vanished. No CPU/memory saturation, restarts, auth failures, or failures on other edges were found; the AMQP 'Restarting Consumer' lines in ts-delivery-service and ts-notification-service and their 33 pre-existing ERROR lines are background noise.", "root_causes": [{"service": "ts-travel-plan-service", "fault_type": "code_error"}], "propagation": [{"from": "ts-travel-plan-service", "to": "ts-ui-dashboard"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | At 1753265019, ts-travel-plan-service began throwing SEVERE IllegalArgumentException 'URI is not absolute' on every request | it makes no statement the records cover |
| not_enough_evidence | The IllegalArgumentException caused ts-travel-plan-service's outbound calls to ts-route-plan-service, ts-seat-service, and ts-train-service to stop entirely | it makes no statement the records cover |
| supported | The user-facing call ts-ui-dashboard -> ts-travel-plan-service went from 0.0% failing to 82.7% failing | recorded: CALLS ('ts-travel-plan-service', 'ts-ui-dashboard') |
| contradicted | The p90 latency of ts-ui-dashboard -> ts-travel-plan-service went from 1.19 s to 3.82 s | ts-travel-plan-service latency-90 went from 1.094 to 0.004581: the values differ |
| not_enough_evidence | The symptoms matched the reported symptoms on all three dashboard pages | it makes no statement the records cover |
| not_enough_evidence | The root cause is a fault in ts-travel-plan-service itself | it makes no statement the records cover |
| not_enough_evidence | ts-travel-plan-service logs show 0 SEVERE lines before 1753265019 and 1940 after 1753265019 | it makes no statement the records cover |
| not_enough_evidence | The SEVERE log lines are 'Servlet.service() ... Request processing failed; nested exception is java.lang.IllegalArgumentException: URI is not absolute' | it makes no statement the records cover |
| not_enough_evidence | ts-travel-plan-service's error metric rose from 0 to 1 | ts-travel-plan-service error went from 0 to 1; not checked: s |
| not_enough_evidence | ts-travel-plan-service's workload rose from 0.5916 to 8.119 | ts-travel-plan-service workload went from 0.5916 to 8.119; not checked: s |
| not_enough_evidence | ts-travel-plan-service's CPU rose from 0.1094 to 0.2347 | ts-travel-plan-service cpu went from 0.1094 to 0.2347; not checked: s |
| not_enough_evidence | ts-travel-plan-service's memory rose from 7.338e+08 to 7.592e+08 | ts-travel-plan-service mem went from 7.338e+08 to 7.592e+08; not checked: s |
| not_enough_evidence | All of ts-travel-plan-service's outbound calls ceased after the onset | it makes no statement the records cover |
| supported | ts-travel-plan-service -> ts-route-plan-service had 142 calls before and none after the onset | recorded: CALLS ('ts-route-plan-service', 'ts-travel-plan-service') |
| supported | ts-travel-plan-service -> ts-seat-service had 644 calls before and none after the onset | recorded: CALLS ('ts-seat-service', 'ts-travel-plan-service') |
| supported | ts-travel-plan-service -> ts-train-service had 322 calls before and none after the onset | recorded: CALLS ('ts-train-service', 'ts-travel-plan-service') |
| supported | ts-route-plan-service workload fell to 0 | ts-route-plan-service workload went from 0.5916 to 0 |
| not_enough_evidence | ts-route-plan-service's calls to ts-route-service (135), ts-travel-service (321), and ts-travel2-service (286) also stopped | it makes no statement the records cover |
| not_enough_evidence | The request fails while constructing the outbound service URI, before any downstream call | it makes no statement the records cover |
| not_enough_evidence | No downstream service is at fault | it makes no statement the records cover |
| not_enough_evidence | ts-ui-dashboard logged errors on /api/v1/travelplanservice/travelPlan/quickest: 0 before and 56 + 18 after | it states no change or value to check |
| not_enough_evidence | ts-ui-dashboard logged errors on /minStation: 0 before and 27 after | it states no change or value to check |
| not_enough_evidence | All other service-to-service calls, mysql, rabbitmq, and ts-auth-service/ts-verification-code-service/ts-security-service show 0.0% failing | it makes no statement the records cover |
| not_enough_evidence | There are no credential or permission anomalies | it makes no statement the records cover |
| not_enough_evidence | The RabbitMQ 'Failed to check/redeclare auto-delete queue(s)' lines are unchanged at 33 before and 33 after | it makes no statement the records cover |
| not_enough_evidence | The RabbitMQ 'Failed to check/redeclare auto-delete queue(s)' lines are pre-existing noise | it makes no statement the records cover |
