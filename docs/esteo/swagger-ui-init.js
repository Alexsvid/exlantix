
window.onload = function() {
  // Build a system
  let url = window.location.search.match(/url=([^&]+)/);
  if (url && url.length > 1) {
    url = decodeURIComponent(url[1]);
  } else {
    url = window.location.origin;
  }
  let options = {
  "swaggerDoc": {
    "openapi": "3.0.0",
    "paths": {
      "/users/v1/profile": {
        "get": {
          "description": "Get user profile",
          "operationId": "ProfileController_find",
          "parameters": [],
          "responses": {
            "200": {
              "description": "Successful got user profile",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/ProfileResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get user profile",
          "tags": [
            "Profile"
          ]
        },
        "patch": {
          "description": "Update user profile",
          "operationId": "ProfileController_update",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ProfileUpdateDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful updated user profile",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/ProfileResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Update user profile",
          "tags": [
            "Profile"
          ]
        }
      },
      "/users/v1/cars": {
        "get": {
          "description": "Find many cars by user",
          "operationId": "UserCarController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "vins",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list user car",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateUserCarResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many cars by user",
          "tags": [
            "User cars"
          ]
        }
      },
      "/users/v1/cars/{id}/csi/send": {
        "post": {
          "description": "Send csi form",
          "operationId": "UserCarController_sendCsi",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "brand",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/BrandEnum"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CsiFormDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful send form csi",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/HandlerFormResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Send csi form",
          "tags": [
            "User cars"
          ]
        }
      },
      "/users/v1/cars/{id}/ssi/send": {
        "post": {
          "description": "Send ssi form",
          "operationId": "UserCarController_sendSsi",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "brand",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/BrandEnum"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SsiFormDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful send form ssi",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/HandlerFormResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Send ssi form",
          "tags": [
            "User cars"
          ]
        }
      },
      "/users/v1/cars/{id}/csi/get": {
        "get": {
          "description": "Get data form csi",
          "operationId": "UserCarController_getCsi",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "brand",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/BrandEnum"
              }
            },
            {
              "name": "wid",
              "required": true,
              "in": "query",
              "schema": {
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got form csi",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CsiFormResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get data form csi",
          "tags": [
            "User cars"
          ]
        }
      },
      "/users/v1/cars/{id}/ssi/get": {
        "get": {
          "description": "Get data form ssi",
          "operationId": "UserCarController_getSsi",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "brand",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/BrandEnum"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got form ssi",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/SsiFormResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get data form ssi",
          "tags": [
            "User cars"
          ]
        }
      },
      "/users/v1/cars/{id}/service-book-pdf": {
        "get": {
          "description": "Get service book pdf",
          "operationId": "UserCarController_getServiceBookPdf",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "brand",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/BrandEnum"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got service book pdf",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "string",
                    "format": "binary"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get service book pdf",
          "tags": [
            "User cars"
          ]
        }
      },
      "/users/v1/cars/{vin}": {
        "patch": {
          "description": "Update user car by vin",
          "operationId": "UserCarController_update",
          "parameters": [
            {
              "name": "vin",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/UpdateUserCarDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful updated user car",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/UserCarUpdResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Update user car by vin",
          "tags": [
            "User cars"
          ]
        }
      },
      "/users/v1/data-policy": {
        "get": {
          "description": "Find many data policy statuses",
          "operationId": "DataPolicyController_findMany",
          "parameters": [
            {
              "name": "type",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "$ref": "#/components/schemas/DataPolicyTypeEnum"
                }
              }
            }
          ],
          "responses": {
            "default": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/DataPolicyListResponse"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many data policy statuses",
          "tags": [
            "Personal data policy"
          ]
        }
      },
      "/users/v1/data-policy/{id}": {
        "post": {
          "description": "Save data policy status",
          "operationId": "DataPolicyController_saveStatus",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": "Successful save data policy status"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Save data policy status",
          "tags": [
            "Personal data policy"
          ]
        },
        "get": {
          "description": "Get data policy by id",
          "operationId": "DataPolicyController_getOne",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got data policy by id",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/DataPolicyResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get data policy by id",
          "tags": [
            "Personal data policy"
          ]
        },
        "delete": {
          "description": "Remove data policy status",
          "operationId": "DataPolicyController_removeDataPolicyStatus",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove data policy status",
          "tags": [
            "Personal data policy"
          ]
        }
      },
      "/users/v1/data-policy/save/bulk": {
        "post": {
          "description": "Save data policy statuses",
          "operationId": "DataPolicyController_saveStatuses",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SaveManyDataPolicyDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful save data policy statuses"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Save data policy statuses",
          "tags": [
            "Personal data policy"
          ]
        }
      },
      "/users/v1/external/cars/add-car-by-docs": {
        "post": {
          "description": "Add car by docs",
          "operationId": "ExternalCarsController_addCarByDocs",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "multipart/form-data": {
                "schema": {
                  "$ref": "#/components/schemas/AddCarByDocsDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful add request on add car"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Add car by docs",
          "tags": [
            "External cars"
          ]
        }
      },
      "/users/v1/external/cars/add-car-by-vin-pts": {
        "post": {
          "description": "Add car by vin pts",
          "operationId": "ExternalCarsController_addCarByVinPts",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/AddCarByVinPtsDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful add request on add car",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/ExternalCarCheckVinPtsResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Add car by vin pts",
          "tags": [
            "External cars"
          ]
        }
      },
      "/users/v1/external/cars": {
        "get": {
          "description": "Find many external cars",
          "operationId": "ExternalCarsController_findMany",
          "parameters": [
            {
              "name": "page",
              "required": false,
              "in": "query",
              "schema": {
                "default": 1,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list external cars",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateInfotechExternalCarResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many external cars",
          "tags": [
            "External cars"
          ]
        }
      },
      "/users/v1/external/cars/{vin}": {
        "get": {
          "operationId": "ExternalCarsController_getByVin",
          "parameters": [
            {
              "name": "vin",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/ExternalCarsDetailResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find detail info car by vin",
          "tags": [
            "External cars"
          ]
        }
      },
      "/users/v1/external/dealers": {
        "get": {
          "operationId": "ExternalDealerController_findAllExternalDealers",
          "parameters": [
            {
              "name": "brand",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/BrandEnum"
              }
            },
            {
              "name": "externalId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "id",
              "required": false,
              "in": "query",
              "schema": {
                "type": "number"
              }
            }
          ],
          "responses": {
            "default": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/ExternalDealerListResponse"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find all external dealers",
          "tags": [
            "External dealers"
          ]
        }
      },
      "/users/v1/service-history": {
        "get": {
          "description": "Find list service history",
          "operationId": "ServiceHistoryController_findMany",
          "parameters": [
            {
              "name": "page",
              "required": false,
              "in": "query",
              "schema": {
                "default": 1,
                "type": "number"
              }
            },
            {
              "name": "vin",
              "required": true,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list service history",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateInfotechServiceHistoryResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find list service history",
          "tags": [
            "Service history"
          ]
        }
      },
      "/users/v1/service-history/{id}": {
        "get": {
          "operationId": "ServiceHistoryController_getById",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "number"
              }
            },
            {
              "name": "vin",
              "required": true,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/ServiceHistoryDetailResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find detail service history by id",
          "tags": [
            "Service history"
          ]
        }
      },
      "/users/v1/polls": {
        "get": {
          "description": "Get user polls",
          "operationId": "UserPollController_all",
          "parameters": [],
          "responses": {
            "200": {
              "description": "Successful got user polls",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/UserPollResponse"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get user polls",
          "tags": [
            "Polls"
          ]
        }
      },
      "/files/v1/files/{path}": {
        "post": {
          "description": "Create file",
          "operationId": "FileController_create",
          "parameters": [
            {
              "name": "aspectRatio",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string",
                "enum": [
                  "square",
                  "rectangle"
                ]
              }
            },
            {
              "name": "resizeMode",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string",
                "enum": [
                  "contain",
                  "cover"
                ]
              }
            },
            {
              "name": "path",
              "required": true,
              "in": "path",
              "schema": {
                "enum": [
                  "users.photos",
                  "users.documents",
                  "community.user_backgrounds",
                  "community.posts",
                  "community.post_comments",
                  "videos.previews",
                  "shop.order_refund",
                  "telematics.feedback"
                ],
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "description": "Create file",
            "content": {
              "multipart/form-data": {
                "schema": {
                  "$ref": "#/components/schemas/CreateFileDto"
                }
              }
            }
          },
          "responses": {
            "201": {
              "description": "Successful created file",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/FileResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Create file",
          "tags": [
            "Files"
          ]
        }
      },
      "/files/v1/files/{path}/{file}": {
        "get": {
          "description": "Get file content",
          "operationId": "FileController_getFile",
          "parameters": [
            {
              "name": "path",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "file",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got file"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get file content",
          "tags": [
            "Files"
          ]
        }
      },
      "/files/v1/files/resize-fields": {
        "patch": {
          "description": "Update files resize fields",
          "operationId": "FileController_updateResizeFields",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/UpdResizeFieldsDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Update files resize fields",
          "tags": [
            "Files"
          ]
        }
      },
      "/content/v1/generations": {
        "get": {
          "description": "Find many generations",
          "operationId": "GenerationController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "models",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list generations",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateGenerationResponse"
                  }
                }
              }
            }
          },
          "summary": "Find many generations",
          "tags": [
            "Generations"
          ]
        }
      },
      "/content/v1/models": {
        "get": {
          "description": "Find many models",
          "operationId": "ModelController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "brands",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "isManualHas",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list models",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateModelResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many models",
          "tags": [
            "Models"
          ]
        }
      },
      "/content/v1/models/external/all": {
        "get": {
          "description": "Find all external models",
          "operationId": "ModelController_findAllExternalModels",
          "parameters": [],
          "responses": {
            "default": {
              "description": "Successful got list all external models",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/ExternalModelResponse"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find all external models",
          "tags": [
            "Models"
          ]
        }
      },
      "/content/v1/versions": {
        "get": {
          "description": "Find many versions",
          "operationId": "VersionController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "vendorId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "number"
              }
            },
            {
              "name": "modelVendorId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list versions",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateVersionResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many versions",
          "tags": [
            "Versions"
          ]
        }
      },
      "/content/v1/publications": {
        "get": {
          "description": "Find many publications",
          "operationId": "PublicationController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "type",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string",
                "enum": [
                  "new",
                  "event",
                  "offer"
                ]
              }
            },
            {
              "name": "tags",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list publications",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginatePublicationResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many publications",
          "tags": [
            "Publications"
          ]
        }
      },
      "/content/v1/publications/{id}": {
        "get": {
          "description": "Find publication",
          "operationId": "PublicationController_find",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got publication",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PublicationResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find publication",
          "tags": [
            "Publications"
          ]
        }
      },
      "/content/v1/publication-tags": {
        "get": {
          "description": "Find many publication tags",
          "operationId": "PublicationTagController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list publication tags",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginatePublicationTagResponse"
                  }
                }
              }
            }
          },
          "summary": "Find many publication tags",
          "tags": [
            "Publication Tags"
          ]
        }
      },
      "/content/v1/publication-tags/{id}": {
        "get": {
          "description": "Find publication tag",
          "operationId": "PublicationTagController_find",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got publication tag",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PublicationTagResponse"
                  }
                }
              }
            }
          },
          "summary": "Find publication tag",
          "tags": [
            "Publication Tags"
          ]
        }
      },
      "/content/v1/manuals": {
        "get": {
          "description": "Find many manuals",
          "operationId": "ManualController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "modelId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "generationId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list manuals",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateManualResponse"
                  }
                }
              }
            }
          },
          "summary": "Find many manuals",
          "tags": [
            "Manuals"
          ]
        }
      },
      "/content/v1/manuals/{id}/sections": {
        "get": {
          "description": "Find many manual sections",
          "operationId": "ManualController_findManySections",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "title",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "isParent",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "parentId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list manual sections",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateManualSectionResponse"
                  }
                }
              }
            }
          },
          "summary": "Find many manual sections",
          "tags": [
            "Manuals"
          ]
        }
      },
      "/content/v1/manuals/{id}/sections/{sectionId}": {
        "get": {
          "description": "Find section",
          "operationId": "ManualController_findSection",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "sectionId",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got manual sections",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/ManualSectionResponse"
                  }
                }
              }
            }
          },
          "summary": "Find section",
          "tags": [
            "Manuals"
          ]
        }
      },
      "/content/v1/app-versions/actual-versions": {
        "get": {
          "description": "Get list actual app versions",
          "operationId": "AppVersionController_findActualVersions",
          "parameters": [],
          "responses": {
            "default": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/AppVersionResponse"
                    }
                  }
                }
              }
            }
          },
          "summary": "Get list actual app versions",
          "tags": [
            "App Versions"
          ]
        }
      },
      "/content/v1/tech-works": {
        "get": {
          "description": "Find many tech works",
          "operationId": "TechWorkController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list tech works",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateTechWorkResponse"
                  }
                }
              }
            }
          },
          "summary": "Find many tech works",
          "tags": [
            "Tech Works"
          ]
        }
      },
      "/content/v1/data": {
        "get": {
          "description": "Get content data",
          "operationId": "ContentDataController_find",
          "parameters": [
            {
              "name": "name",
              "required": true,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "default": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/ContentDataResponse"
                  }
                }
              }
            }
          },
          "summary": "Get content data",
          "tags": [
            "Content data"
          ]
        }
      },
      "/content/v1/config": {
        "get": {
          "description": "Find config",
          "operationId": "ConfigController_find",
          "parameters": [],
          "responses": {
            "200": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find config",
          "tags": [
            "Config"
          ]
        }
      },
      "/content/v1/car-images": {
        "get": {
          "description": "Find many car images",
          "operationId": "CarImageController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "models[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "versions[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "colors[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "tags[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "brands[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "order",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "field",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list car images",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCarImageResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many car images",
          "tags": [
            "Car images"
          ]
        }
      },
      "/content/v1/stories": {
        "get": {
          "description": "Find many stories",
          "operationId": "StoryController_findMany",
          "parameters": [
            {
              "name": "position",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/StoriesPositionEnum"
              }
            }
          ],
          "responses": {
            "default": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/StoriesResponse"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many stories",
          "tags": [
            "Stories"
          ]
        }
      },
      "/content/v1/stories/{id}": {
        "get": {
          "description": "Find story",
          "operationId": "StoryController_find",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got story",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/StoryResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find story",
          "tags": [
            "Stories"
          ]
        },
        "post": {
          "description": "Save history story",
          "operationId": "StoryController_saveHistory",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SaveHistoryStoryDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful save history story"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Save history story",
          "tags": [
            "Stories"
          ]
        }
      },
      "/content/v1/stories/{id}/pages/{pageId}/comments": {
        "post": {
          "description": "Save comment story page",
          "operationId": "StoryController_saveComment",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "pageId",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SaveCommentStoryPageDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful save comment story page"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Save comment story page",
          "tags": [
            "Stories"
          ]
        }
      },
      "/content/v1/stories/{id}/pages/{pageId}/reactions": {
        "post": {
          "description": "Save reaction story page",
          "operationId": "StoryController_saveReaction",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "pageId",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SaveReactionStoryPageDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful save reaction story page"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Save reaction story page",
          "tags": [
            "Stories"
          ]
        }
      },
      "/images/v1/images/{path}/{file}": {
        "get": {
          "description": "Get image",
          "operationId": "ImageController_getImage",
          "parameters": [
            {
              "name": "path",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "file",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got image"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get image",
          "tags": [
            "Images"
          ]
        }
      },
      "/forms/v1/feedback": {
        "post": {
          "operationId": "FeedbackFormController_create",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CreateFeedbackFormDto"
                }
              }
            }
          },
          "responses": {
            "201": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Feedback Forms"
          ]
        }
      },
      "/forms/v1/leads/{id}": {
        "get": {
          "operationId": "LeadController_find",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "entity",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/LeadEntityEnum"
              }
            },
            {
              "name": "externalId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "type",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/LeadTypeEnum"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got lead",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/LeadResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find lead",
          "tags": [
            "Leads"
          ]
        }
      },
      "/forms/v1/leads": {
        "get": {
          "description": "Find many leads",
          "operationId": "LeadController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "id",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "entity",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/LeadEntityEnum"
              }
            },
            {
              "name": "externalId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "type",
              "required": false,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/LeadTypeEnum"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list leads",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateLeadResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many leads",
          "tags": [
            "Leads"
          ]
        }
      },
      "/forms/v1/requests/test-drive": {
        "post": {
          "description": "Send form test drive",
          "operationId": "FormsController_sendTestDriveForm",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TestDriveDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful send form test drive"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Send form test drive",
          "tags": [
            "Forms"
          ]
        }
      },
      "/forms/v1/requests/service-record": {
        "post": {
          "description": "Send form service record",
          "operationId": "FormsController_sendServiceRecordForm",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ServiceRecordDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful send form service record"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Send form service record",
          "tags": [
            "Forms"
          ]
        }
      },
      "/forms/v1/requests/contacting-manufacturer": {
        "post": {
          "description": "Форма: Обращение к производителю",
          "operationId": "FormsController_sendContactingManufacturerForm",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ContactingManufacturerDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": "Successful send form contacting manufacturer"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Форма: Обращение к производителю",
          "tags": [
            "Forms"
          ]
        }
      },
      "/forms/v1/requests/contacting-manufacturer/request-types": {
        "get": {
          "description": "Получить типы заявок по в форме: Обращение к производителю",
          "operationId": "FormsController_getContactingManufacturerRequestTypesForm",
          "parameters": [],
          "responses": {
            "200": {
              "description": "Successful send form contacting manufacturer",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/ContactingManufacturerRequestDirectionDto"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Получить типы заявок по в форме: Обращение к производителю",
          "tags": [
            "Forms"
          ]
        }
      },
      "/forms/v1/requests/service-record/slots": {
        "get": {
          "description": "Get maintenance slots",
          "operationId": "FormsController_getMaintenanceSchedule",
          "parameters": [
            {
              "name": "date",
              "required": true,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "dealerCode",
              "required": true,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "default": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/ServiceRecordScheduleResponse"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get maintenance slots",
          "tags": [
            "Forms"
          ]
        }
      },
      "/notifications/v1/notifications": {
        "get": {
          "description": "Find many notification",
          "operationId": "NotificationController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "isRead",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "types",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "$ref": "#/components/schemas/NotificationTypeEnum"
                }
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list notification",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateNotificationResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many notification",
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/notifications/read-all": {
        "post": {
          "operationId": "NotificationController_readAll",
          "parameters": [],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/notifications/read": {
        "post": {
          "operationId": "NotificationController_read",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/DeleteNotificationsDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/notifications/delete-all": {
        "post": {
          "operationId": "NotificationController_deleteAll",
          "parameters": [],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/notifications/delete": {
        "post": {
          "operationId": "NotificationController_delete",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/DeleteNotificationsDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/notifications/count": {
        "get": {
          "description": "Find count unread notification",
          "operationId": "NotificationController_count",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "isRead",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "types",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "$ref": "#/components/schemas/NotificationTypeEnum"
                }
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got count",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "number"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find count unread notification",
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/notifications/{title}/set-reached": {
        "patch": {
          "operationId": "NotificationController_setReached",
          "parameters": [
            {
              "name": "title",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/notifications/{title}/set-opened": {
        "patch": {
          "operationId": "NotificationController_setOpened",
          "parameters": [
            {
              "name": "title",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Notifications"
          ]
        }
      },
      "/notifications/v1/push-notifications/add-token": {
        "post": {
          "operationId": "PushNotificationController_addToken",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/PushNotificationDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Push Notifications"
          ]
        }
      },
      "/notifications/v1/push-notifications/delete-token": {
        "post": {
          "operationId": "PushNotificationController_deleteToken",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/PushNotificationDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Push Notifications"
          ]
        }
      },
      "/notifications/v1/push-notifications/remove-user": {
        "post": {
          "operationId": "PushNotificationController_removeUser",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/PushNotificationDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "tags": [
            "Push Notifications"
          ]
        }
      },
      "/bonuses/v1/count": {
        "get": {
          "description": "Get user bonus count",
          "operationId": "BonusController_count",
          "parameters": [],
          "responses": {
            "200": {
              "description": "Successful got user bonus count",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "number"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get user bonus count",
          "tags": [
            "Bonuses"
          ]
        }
      },
      "/bonuses/v1/history": {
        "get": {
          "description": "Get user bonus history",
          "operationId": "BonusController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list user bonus history",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateBonusLogResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get user bonus history",
          "tags": [
            "Bonuses"
          ]
        }
      },
      "/bonuses/v1/upcoming-expire": {
        "get": {
          "description": "Get list upcoming expired bonus logs",
          "operationId": "BonusController_findActualVersions",
          "parameters": [],
          "responses": {
            "default": {
              "description": "",
              "content": {
                "application/json": {
                  "schema": {
                    "type": "array",
                    "items": {
                      "$ref": "#/components/schemas/BonusUpcomingExpireResponse"
                    }
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get list upcoming expired bonus logs",
          "tags": [
            "Bonuses"
          ]
        }
      },
      "/videos/v1/videos/{path}/{file}": {
        "get": {
          "description": "Get video",
          "operationId": "VideoController_getVideo",
          "parameters": [
            {
              "name": "path",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "file",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got video"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get video",
          "tags": [
            "Videos"
          ]
        }
      },
      "/videos/v1/videos/{videoId}": {
        "post": {
          "description": "Set preview on video",
          "operationId": "VideoController_setPreview",
          "parameters": [
            {
              "name": "videoId",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SetPreviewDto"
                }
              }
            }
          },
          "responses": {
            "201": {
              "description": "Successful set preview on video",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/VideoResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Set preview on video",
          "tags": [
            "Videos"
          ]
        }
      },
      "/community/v1/default-backgrounds": {
        "get": {
          "description": "Find many default background images",
          "operationId": "CommunityController_getDefaultBackgrounds",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list default background images",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateFileResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many default background images",
          "tags": [
            "Community"
          ]
        }
      },
      "/community/v1/find": {
        "get": {
          "description": "Find in community",
          "operationId": "CommunityController_find",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "str",
              "required": true,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "type",
              "required": true,
              "in": "query",
              "schema": {
                "$ref": "#/components/schemas/CommunityFindType"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list find items",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityFindResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find in community",
          "tags": [
            "Community"
          ]
        }
      },
      "/community/v1/posts/tags": {
        "get": {
          "description": "Find many tags",
          "operationId": "CommunityPostTagController_findManyTags",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list tags",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityPostTagResponse"
                  }
                }
              }
            }
          },
          "summary": "Find many tags",
          "tags": [
            "Community post tags"
          ]
        }
      },
      "/community/v1/profile": {
        "get": {
          "description": "Get user profile",
          "operationId": "CommunityProfileController_find",
          "parameters": [],
          "responses": {
            "200": {
              "description": "Successful got user profile",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityProfileResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get user profile",
          "tags": [
            "Community profile"
          ]
        },
        "patch": {
          "description": "Update community user profile",
          "operationId": "CommunityProfileController_update",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityProfileUpdateDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful updated user profile",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityProfileResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Update community user profile",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/followings": {
        "get": {
          "description": "Get followings",
          "operationId": "CommunityProfileController_followings",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list followings",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityProfileFollowingResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get followings",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/followings/add": {
        "post": {
          "description": "Add following profile",
          "operationId": "CommunityProfileController_addFollowing",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityProfileFollowingDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Add following profile",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/followings/remove": {
        "post": {
          "description": "Remove following profile",
          "operationId": "CommunityProfileController_removeFollowing",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityProfileFollowingDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove following profile",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/followers": {
        "get": {
          "description": "Get followers",
          "operationId": "CommunityProfileController_followers",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list followers",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityProfileFollowerResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get followers",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/followers/remove": {
        "post": {
          "description": "Remove follower profile",
          "operationId": "CommunityProfileController_removeFollower",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityProfileFollowerDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove follower profile",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/{id}/add-to-blacklist": {
        "post": {
          "description": "Add profile to black list",
          "operationId": "CommunityProfileController_addProfileToBlackList",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Add profile to black list",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/{id}/remove-from-blacklist": {
        "post": {
          "description": "Remove profile from black list",
          "operationId": "CommunityProfileController_removeProfileFromBlackList",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove profile from black list",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/unban-profile-request": {
        "post": {
          "description": "Create unban profile request",
          "operationId": "CommunityProfileController_createUnbanRequestProfile",
          "parameters": [],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Create unban profile request",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/profile/{id}/set-report": {
        "post": {
          "description": "Create profile report",
          "operationId": "CommunityProfileController_setProfileReport",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityProfileReportDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Create profile report",
          "tags": [
            "Community profile"
          ]
        }
      },
      "/community/v1/posts": {
        "get": {
          "description": "Find many posts",
          "operationId": "CommunityPostController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "tagIds[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "userIds[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "isLike",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "timeInterval",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "isDefault",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "hashtags[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "isFollowing",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "createdAt",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string",
                "enum": [
                  "asc",
                  "desc"
                ]
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list posts",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityPostResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many posts",
          "tags": [
            "Community posts"
          ]
        },
        "post": {
          "description": "Create post",
          "operationId": "CommunityPostController_create",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityPostCreateDto"
                }
              }
            }
          },
          "responses": {
            "201": {
              "description": "Successful created post",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityPostResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Create post",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/profile": {
        "get": {
          "description": "Find many posts profile",
          "operationId": "CommunityPostController_findManyProfile",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "timeInterval",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "userId",
              "required": true,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "createdAt",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string",
                "enum": [
                  "asc",
                  "desc"
                ]
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list posts profile",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityPostProfileResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many posts profile",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/{id}": {
        "get": {
          "description": "Get post by id",
          "operationId": "CommunityPostController_find",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got post",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityPostResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get post by id",
          "tags": [
            "Community posts"
          ]
        },
        "patch": {
          "description": "Update post by id",
          "operationId": "CommunityPostController_update",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityPostUpdateDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful update post",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityPostResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Update post by id",
          "tags": [
            "Community posts"
          ]
        },
        "delete": {
          "description": "Delete post by id",
          "operationId": "CommunityPostController_delete",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": "Successful deleted post"
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Delete post by id",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/{id}/report": {
        "post": {
          "description": "Create post report",
          "operationId": "CommunityPostController_setPostReport",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityPostReportDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Create post report",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/{id}/comments": {
        "get": {
          "description": "Find many comments",
          "operationId": "CommunityPostController_findManyComments",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "parentId",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "sort[createdAt]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string",
                "enum": [
                  "asc",
                  "desc"
                ]
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list comments",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityPostCommentResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many comments",
          "tags": [
            "Community posts"
          ]
        },
        "post": {
          "description": "Create post comment",
          "operationId": "CommunityPostController_createPostComment",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityPostCommentCreateDto"
                }
              }
            }
          },
          "responses": {
            "200": {
              "description": "Successful create post comment",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityPostCommentResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Create post comment",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/{id}/likes": {
        "get": {
          "description": "Find many post likes",
          "operationId": "CommunityPostController_findManyLikes",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list post likes",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityPostLikeUsersResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many post likes",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/new/count": {
        "get": {
          "description": "Find new posts count",
          "operationId": "CommunityPostController_findNewPostsCount",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "tagIds[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "userIds[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "isLike",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "timeInterval",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            },
            {
              "name": "isDefault",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "hashtags[]",
              "required": false,
              "in": "query",
              "schema": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            {
              "name": "isFollowing",
              "required": false,
              "in": "query",
              "schema": {
                "type": "boolean"
              }
            },
            {
              "name": "createdAt",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string",
                "enum": [
                  "asc",
                  "desc"
                ]
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got new posts count",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityPostsCountResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find new posts count",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/{id}/unattached": {
        "post": {
          "description": "Unattached post",
          "operationId": "CommunityPostController_unattachedPost",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Unattached post",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/posts/{id}/like": {
        "post": {
          "description": "Set like",
          "operationId": "CommunityPostController_setLike",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Set like",
          "tags": [
            "Community posts"
          ]
        },
        "delete": {
          "description": "Remove like",
          "operationId": "CommunityPostController_removeLike",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove like",
          "tags": [
            "Community posts"
          ]
        }
      },
      "/community/v1/comments/{id}/like": {
        "post": {
          "description": "Set post comment like",
          "operationId": "CommunityPostCommentController_setPostCommentLike",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Set post comment like",
          "tags": [
            "Community post comments"
          ]
        },
        "delete": {
          "description": "Remove post comment like",
          "operationId": "CommunityPostCommentController_removePostCommentLike",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove post comment like",
          "tags": [
            "Community post comments"
          ]
        }
      },
      "/community/v1/comments/{id}/dislike": {
        "post": {
          "description": "Set post comment dislike",
          "operationId": "CommunityPostCommentController_setPostCommentDislike",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Set post comment dislike",
          "tags": [
            "Community post comments"
          ]
        },
        "delete": {
          "description": "Remove post comment dislike",
          "operationId": "CommunityPostCommentController_removePostCommentDislike",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove post comment dislike",
          "tags": [
            "Community post comments"
          ]
        }
      },
      "/community/v1/comments/{id}/report": {
        "post": {
          "description": "Set post comment report",
          "operationId": "CommunityPostCommentController_setPostCommentReport",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityPostCommentReportDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Set post comment report",
          "tags": [
            "Community post comments"
          ]
        }
      },
      "/community/v1/comments/{id}": {
        "get": {
          "description": "Get post comment by id",
          "operationId": "CommunityPostCommentController_find",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got post comment by id",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityPostCommentResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get post comment by id",
          "tags": [
            "Community post comments"
          ]
        },
        "delete": {
          "description": "Remove post comment",
          "operationId": "CommunityPostCommentController_removePostComment",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Remove post comment",
          "tags": [
            "Community post comments"
          ]
        }
      },
      "/community/v1/users/{id}": {
        "get": {
          "description": "Get user",
          "operationId": "CommunityUserController_find",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got user",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/CommunityUserResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Get user",
          "tags": [
            "Community users"
          ]
        }
      },
      "/community/v1/users": {
        "get": {
          "description": "Find many users for list",
          "operationId": "CommunityUserController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            },
            {
              "name": "nickname",
              "required": false,
              "in": "query",
              "schema": {
                "type": "string"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got users for list",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityUserResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many users for list",
          "tags": [
            "Community users"
          ]
        }
      },
      "/community/v1/user-report-reasons": {
        "get": {
          "description": "Find many profile report reasons",
          "operationId": "CommunityProfileReportReasonController_findMany",
          "parameters": [
            {
              "name": "take",
              "required": false,
              "in": "query",
              "schema": {
                "default": 10,
                "type": "number"
              }
            },
            {
              "name": "skip",
              "required": false,
              "in": "query",
              "schema": {
                "default": 0,
                "type": "number"
              }
            }
          ],
          "responses": {
            "200": {
              "description": "Successful got list profile report reasons",
              "content": {
                "application/json": {
                  "schema": {
                    "$ref": "#/components/schemas/PaginateCommunityProfileReportReasonResponse"
                  }
                }
              }
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Find many profile report reasons",
          "tags": [
            "Profile Report Reasons"
          ]
        }
      },
      "/community/v1/reposts": {
        "post": {
          "description": "Create repost",
          "operationId": "CommunityRepostController_createRepost",
          "parameters": [],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityRepostCreateDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Create repost",
          "tags": [
            "Community reposts"
          ]
        }
      },
      "/community/v1/reposts/{id}": {
        "patch": {
          "description": "Update repost",
          "operationId": "CommunityRepostController_updateRepost",
          "parameters": [
            {
              "name": "id",
              "required": true,
              "in": "path",
              "schema": {
                "type": "string"
              }
            }
          ],
          "requestBody": {
            "required": true,
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/CommunityRepostUpdateDto"
                }
              }
            }
          },
          "responses": {
            "204": {
              "description": ""
            }
          },
          "security": [
            {
              "bearer": []
            }
          ],
          "summary": "Update repost",
          "tags": [
            "Community reposts"
          ]
        }
      }
    },
    "info": {
      "title": "Esteo API",
      "description": "API description",
      "version": "1.0",
      "contact": {}
    },
    "tags": [],
    "servers": [],
    "components": {
      "securitySchemes": {
        "bearer": {
          "scheme": "bearer",
          "bearerFormat": "JWT",
          "type": "http"
        }
      },
      "schemas": {
        "PaginateUserCarResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/UserCarResponse"
              }
            }
          }
        },
        "PaginateCarImageResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CarImageResponse"
              }
            }
          }
        },
        "PaginatePublicationResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/PublicationResponse"
              }
            }
          }
        },
        "PaginatePublicationTagResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/PublicationTagResponse"
              }
            }
          }
        },
        "PaginateNotificationResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/NotificationResponse"
              }
            }
          }
        },
        "PaginateFileResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FileResponse"
              }
            }
          }
        },
        "PaginateCommunityPostTagResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostTagResponse"
              }
            }
          }
        },
        "PaginateCommunityPostResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostResponse"
              }
            }
          }
        },
        "PaginateCommunityProfileFollowerResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityProfileFollowerResponse"
              }
            }
          }
        },
        "PaginateCommunityProfileFollowingResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityProfileFollowingResponse"
              }
            }
          }
        },
        "PaginateCommunityPostCommentResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostCommentResponse"
              }
            }
          }
        },
        "PaginateBonusLogResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/BonusLogResponse"
              }
            }
          }
        },
        "PaginateModelResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ModelResponse"
              }
            }
          }
        },
        "PaginateManualResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ManualResponse"
              }
            }
          }
        },
        "PaginateManualSectionResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ManualSectionResponse"
              }
            }
          }
        },
        "PaginateTechWorkResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/TechWorkResponse"
              }
            }
          }
        },
        "PaginateCommunityProfileReportReasonResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityProfileReportReasonResponse"
              }
            }
          }
        },
        "PaginateCommunityPostLikeUsersResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostLikeUsersResponse"
              }
            }
          }
        },
        "PaginateCommunityUserResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityUserResponse"
              }
            }
          }
        },
        "PaginateVersionResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/VersionResponse"
              }
            }
          }
        },
        "PaginateCommunityFindResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "anyOf": [
                  {
                    "$ref": "#/components/schemas/CommunityPostResponse"
                  },
                  {
                    "$ref": "#/components/schemas/CommunityUserResponse"
                  }
                ]
              }
            }
          }
        },
        "PaginateCommunityPostProfileResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostProfileResponse"
              }
            }
          }
        },
        "PaginateInfotechExternalCarResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaInfotechResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ExternalCarResponse"
              }
            }
          }
        },
        "PaginateLeadResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/LeadResponse"
              }
            }
          }
        },
        "PaginateGenerationResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/GenerationResponse"
              }
            }
          }
        },
        "PaginateInfotechServiceHistoryResponse": {
          "type": "object",
          "properties": {
            "meta": {
              "$ref": "#/components/schemas/PaginateMetaInfotechResponse"
            },
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ServiceHistoryResponse"
              }
            }
          }
        },
        "FileAspectRatioEnum": {
          "type": "string",
          "enum": [
            "square",
            "rectangle"
          ]
        },
        "FileResizeModeEnum": {
          "type": "string",
          "enum": [
            "contain",
            "cover"
          ]
        },
        "ImageResponse": {
          "type": "object",
          "properties": {
            "original": {
              "type": "string"
            },
            "fullUrlOriginal": {
              "type": "string"
            },
            "aspectRatio": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileAspectRatioEnum"
                }
              ]
            },
            "resizeMode": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileResizeModeEnum"
                }
              ]
            },
            "width": {
              "type": "number"
            },
            "height": {
              "type": "number"
            },
            "presets": {
              "type": "object",
              "additionalProperties": {
                "type": "string"
              },
              "example": {
                "x1": "url",
                "x2": "url",
                "x3": "url"
              }
            },
            "fullUrlPresets": {
              "type": "object",
              "additionalProperties": {
                "type": "string"
              },
              "example": {
                "x1": "url",
                "x2": "url",
                "x3": "url"
              }
            }
          },
          "required": [
            "original",
            "fullUrlOriginal",
            "width",
            "height",
            "presets",
            "fullUrlPresets"
          ]
        },
        "VideoResponse": {
          "type": "object",
          "properties": {
            "original": {
              "type": "string"
            },
            "fullUrlOriginal": {
              "type": "string"
            },
            "preview": {
              "$ref": "#/components/schemas/ImageResponse"
            }
          },
          "required": [
            "original",
            "fullUrlOriginal",
            "preview"
          ]
        },
        "FileResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "mimetype": {
              "type": "string"
            },
            "url": {
              "type": "string"
            },
            "fullUrl": {
              "type": "string"
            },
            "size": {
              "type": "number"
            },
            "image": {
              "$ref": "#/components/schemas/ImageResponse"
            },
            "video": {
              "$ref": "#/components/schemas/VideoResponse"
            },
            "description": {
              "type": "string",
              "nullable": true
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "mimetype",
            "url",
            "fullUrl",
            "size",
            "createdAt"
          ]
        },
        "ProfileResponse": {
          "type": "object",
          "properties": {
            "photo": {
              "oneOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                },
                {
                  "type": "null"
                }
              ],
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ]
            },
            "gender": {
              "type": "string",
              "nullable": true
            },
            "birthDate": {
              "format": "date-time",
              "type": "string",
              "nullable": true
            },
            "username": {
              "type": "string",
              "nullable": true
            },
            "aboutMe": {
              "type": "string",
              "nullable": true
            },
            "firstName": {
              "type": "string",
              "nullable": true
            },
            "middleName": {
              "type": "string",
              "nullable": true
            },
            "lastName": {
              "type": "string",
              "nullable": true
            },
            "status": {
              "type": "string",
              "nullable": true
            },
            "email": {
              "type": "string",
              "nullable": true
            }
          },
          "required": [
            "gender",
            "birthDate",
            "username",
            "aboutMe",
            "firstName",
            "middleName",
            "lastName",
            "email"
          ]
        },
        "Gender": {
          "type": "string",
          "enum": [
            "male",
            "female"
          ]
        },
        "ProfileUpdateDto": {
          "type": "object",
          "properties": {
            "photoId": {
              "type": "string",
              "nullable": true
            },
            "gender": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/Gender"
                }
              ]
            },
            "birthDate": {
              "type": "string",
              "example": "2000-10-10"
            },
            "aboutMe": {
              "type": "string"
            },
            "firstName": {
              "type": "string"
            },
            "lastName": {
              "type": "string"
            },
            "middleName": {
              "type": "string"
            },
            "email": {
              "type": "string"
            }
          }
        },
        "FormAnswersDto": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "isActive": {
              "type": "boolean"
            },
            "textValue": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "isActive"
          ]
        },
        "FormSlidersDto": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "value": {
              "type": "number"
            },
            "textValue": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "value"
          ]
        },
        "CsiFormDto": {
          "type": "object",
          "properties": {
            "secondaryAnswers": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FormAnswersDto"
              }
            },
            "sliders": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FormSlidersDto"
              }
            },
            "wid": {
              "type": "number"
            },
            "ctid": {
              "type": "number"
            },
            "comment": {
              "type": "string"
            }
          },
          "required": [
            "secondaryAnswers",
            "sliders",
            "wid",
            "ctid"
          ]
        },
        "BrandEnum": {
          "type": "string",
          "enum": [
            "exeed"
          ]
        },
        "HandlerFormResponse": {
          "type": "object",
          "properties": {
            "errorInfo": {
              "type": "string"
            },
            "userInfo": {
              "type": "string"
            }
          }
        },
        "SsiFormDto": {
          "type": "object",
          "properties": {
            "ctid": {
              "type": "number"
            },
            "did": {
              "type": "number"
            },
            "secondaryAnswers": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FormAnswersDto"
              }
            },
            "primaryAnswers": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FormAnswersDto"
              }
            },
            "sliders": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FormSlidersDto"
              }
            },
            "comment": {
              "type": "string"
            }
          },
          "required": [
            "ctid",
            "did",
            "secondaryAnswers",
            "primaryAnswers",
            "sliders"
          ]
        },
        "CsiSurveyModelHeader": {
          "type": "object",
          "properties": {
            "headerText": {
              "type": "string"
            }
          },
          "required": [
            "headerText"
          ]
        },
        "CsiPrimaryQuestionModelList": {
          "type": "object",
          "properties": {
            "questionId": {
              "type": "string"
            },
            "descr": {
              "type": "string"
            },
            "answerTypeId": {
              "type": "number"
            },
            "happyIndex": {
              "type": "number"
            }
          },
          "required": [
            "questionId",
            "descr",
            "answerTypeId",
            "happyIndex"
          ]
        },
        "CsiSecondaryQuestionModelList": {
          "type": "object",
          "properties": {
            "questionId": {
              "type": "string"
            },
            "masterQuestionId": {
              "type": "string"
            },
            "descr": {
              "type": "string"
            },
            "happyIndexMin": {
              "type": "number"
            },
            "happyIndexMax": {
              "type": "number"
            },
            "happyIndex": {
              "type": "number"
            },
            "answerTypeId": {
              "type": "number"
            },
            "masterQuestionAnswerId": {
              "type": "string"
            }
          },
          "required": [
            "questionId",
            "masterQuestionId",
            "descr",
            "happyIndexMin",
            "happyIndexMax",
            "happyIndex",
            "answerTypeId",
            "masterQuestionAnswerId"
          ]
        },
        "CsiPossibleAnswerModelList": {
          "type": "object",
          "properties": {
            "answerId": {
              "type": "string"
            },
            "questionId": {
              "type": "string"
            },
            "descr": {
              "type": "string"
            },
            "isTextAnswer": {
              "type": "boolean"
            },
            "isChecked": {
              "type": "boolean"
            },
            "textValue": {
              "type": "string"
            }
          },
          "required": [
            "answerId",
            "questionId",
            "descr",
            "isTextAnswer",
            "isChecked",
            "textValue"
          ]
        },
        "CsiFormResponse": {
          "type": "object",
          "properties": {
            "personDescr": {
              "type": "string"
            },
            "isOwner": {
              "type": "boolean"
            },
            "surveyModelHeader": {
              "$ref": "#/components/schemas/CsiSurveyModelHeader"
            },
            "primaryQuestionModelList": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CsiPrimaryQuestionModelList"
              }
            },
            "secondaryQuestionModelList": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CsiSecondaryQuestionModelList"
              }
            },
            "possibleAnswerModelList": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CsiPossibleAnswerModelList"
              }
            }
          },
          "required": [
            "personDescr",
            "isOwner",
            "surveyModelHeader",
            "primaryQuestionModelList",
            "secondaryQuestionModelList",
            "possibleAnswerModelList"
          ]
        },
        "SsiPrimaryQuestionModelList": {
          "type": "object",
          "properties": {
            "questionId": {
              "type": "string"
            },
            "descr": {
              "type": "string"
            },
            "notes": {
              "type": "string"
            },
            "answerTypeId": {
              "type": "number"
            },
            "happyIndex": {
              "type": "number"
            }
          },
          "required": [
            "questionId",
            "descr",
            "notes",
            "answerTypeId",
            "happyIndex"
          ]
        },
        "SsiPrimaryAnswerModelList": {
          "type": "object",
          "properties": {
            "questionId": {
              "type": "string"
            },
            "descr": {
              "type": "string"
            },
            "isTextAnswer": {
              "type": "boolean"
            },
            "isChecked": {
              "type": "boolean"
            },
            "answerId": {
              "type": "string"
            },
            "textValue": {
              "type": "string"
            }
          },
          "required": [
            "questionId",
            "descr",
            "isTextAnswer",
            "isChecked",
            "answerId",
            "textValue"
          ]
        },
        "SsiSecondaryQuestionModelList": {
          "type": "object",
          "properties": {
            "questionId": {
              "type": "string"
            },
            "masterQuestionId": {
              "type": "string"
            },
            "descr": {
              "type": "string"
            },
            "happyIndexMin": {
              "type": "number"
            },
            "happyIndexMax": {
              "type": "number"
            },
            "answerTypeId": {
              "type": "number"
            },
            "masterQuestionAnswerId": {
              "type": "string"
            }
          },
          "required": [
            "questionId",
            "masterQuestionId",
            "descr",
            "happyIndexMin",
            "happyIndexMax",
            "answerTypeId",
            "masterQuestionAnswerId"
          ]
        },
        "SsiPossibleAnswerModelList": {
          "type": "object",
          "properties": {
            "answerId": {
              "type": "string"
            },
            "questionId": {
              "type": "string"
            },
            "descr": {
              "type": "string"
            },
            "isTextAnswer": {
              "type": "boolean"
            },
            "isChecked": {
              "type": "boolean"
            },
            "textValue": {
              "type": "string"
            }
          },
          "required": [
            "answerId",
            "questionId",
            "descr",
            "isTextAnswer",
            "isChecked",
            "textValue"
          ]
        },
        "SsiFormResponse": {
          "type": "object",
          "properties": {
            "headerText": {
              "type": "string"
            },
            "carDescr": {
              "type": "string"
            },
            "isReadOnlySurvey": {
              "type": "boolean"
            },
            "primaryQuestionModelList": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/SsiPrimaryQuestionModelList"
              }
            },
            "primaryAnswerModelList": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/SsiPrimaryAnswerModelList"
              }
            },
            "secondaryQuestionModelList": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/SsiSecondaryQuestionModelList"
              }
            },
            "possibleAnswerModelList": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/SsiPossibleAnswerModelList"
              }
            }
          },
          "required": [
            "headerText",
            "carDescr",
            "isReadOnlySurvey",
            "primaryQuestionModelList",
            "primaryAnswerModelList",
            "secondaryQuestionModelList",
            "possibleAnswerModelList"
          ]
        },
        "UpdateUserCarDto": {
          "type": "object",
          "properties": {
            "licencePlate": {
              "type": "string"
            }
          },
          "required": [
            "licencePlate"
          ]
        },
        "UserCarUpdResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "vin": {
              "type": "string"
            },
            "licencePlate": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "vin",
            "licencePlate"
          ]
        },
        "DataPolicyTypeEnum": {
          "type": "string",
          "enum": [
            "privacy",
            "mobile",
            "bonuses",
            "community",
            "shop",
            "TelematicsIOV",
            "mobile_license",
            "marketing"
          ]
        },
        "DataPolicyListResponse": {
          "type": "object",
          "properties": {
            "type": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/DataPolicyTypeEnum"
                }
              ]
            },
            "policyId": {
              "type": "string"
            },
            "dateReading": {
              "type": "boolean"
            }
          },
          "required": [
            "type",
            "policyId"
          ]
        },
        "DataPolicyResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "data": {
              "type": "string"
            },
            "type": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/DataPolicyTypeEnum"
                }
              ]
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "data",
            "type",
            "createdAt",
            "updatedAt"
          ]
        },
        "SaveManyDataPolicyDto": {
          "type": "object",
          "properties": {
            "policyIds": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          },
          "required": [
            "policyIds"
          ]
        },
        "ExternalCarResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "number"
            },
            "vin": {
              "type": "string"
            },
            "reqNumber": {
              "type": "string",
              "nullable": true
            },
            "ownBegin": {
              "format": "date-time",
              "type": "string",
              "nullable": true
            },
            "name": {
              "type": "string"
            },
            "isConfirmed": {
              "type": "number"
            },
            "isPrimary": {
              "type": "boolean",
              "nullable": true
            },
            "isTelematics": {
              "type": "boolean",
              "nullable": true
            },
            "versionId": {
              "type": "number",
              "nullable": true
            },
            "modelId": {
              "type": "number",
              "nullable": true
            },
            "brandId": {
              "type": "number",
              "nullable": true
            },
            "colorId": {
              "type": "number",
              "nullable": true
            },
            "warrantyBeginDate": {
              "format": "date-time",
              "type": "string",
              "nullable": true
            },
            "licencePlate": {
              "type": "string",
              "nullable": true
            },
            "isShowBrand": {
              "type": "boolean"
            }
          },
          "required": [
            "id",
            "vin",
            "reqNumber",
            "ownBegin",
            "name",
            "isConfirmed",
            "versionId",
            "modelId",
            "brandId",
            "colorId",
            "warrantyBeginDate",
            "licencePlate",
            "isShowBrand"
          ]
        },
        "AddCarByDocsDto": {
          "type": "object",
          "properties": {
            "vin": {
              "type": "string",
              "example": "LVTDD11B1ND111111"
            },
            "firstName": {
              "type": "string"
            },
            "lastName": {
              "type": "string"
            },
            "middleName": {
              "type": "string"
            },
            "phone": {
              "type": "string"
            },
            "email": {
              "type": "string"
            },
            "files": {
              "type": "array",
              "items": {
                "type": "string",
                "format": "binary"
              }
            }
          },
          "required": [
            "vin",
            "firstName",
            "lastName",
            "middleName",
            "phone",
            "files"
          ]
        },
        "AddCarByVinPtsDto": {
          "type": "object",
          "properties": {
            "vin": {
              "type": "string",
              "example": "LVTDD11B1ND111111"
            },
            "ptsNumber": {
              "type": "string",
              "example": "111111111111111"
            }
          },
          "required": [
            "vin",
            "ptsNumber"
          ]
        },
        "ExternalCarCheckVinPtsResponse": {
          "type": "object",
          "properties": {
            "isConfirmed": {
              "type": "boolean"
            }
          },
          "required": [
            "isConfirmed"
          ]
        },
        "ExternalCarsDetailResponse": {
          "type": "object",
          "properties": {
            "vin": {
              "type": "string"
            },
            "brandId": {
              "type": "number"
            },
            "brandName": {
              "type": "string",
              "nullable": true
            },
            "modelId": {
              "type": "number",
              "nullable": true
            },
            "modelName": {
              "type": "string",
              "nullable": true
            },
            "versionId": {
              "type": "number",
              "nullable": true
            },
            "versionName": {
              "type": "string",
              "nullable": true
            },
            "dealerCode": {
              "type": "string",
              "nullable": true
            },
            "yearProd": {
              "type": "number",
              "nullable": true
            },
            "transmissionId": {
              "type": "number",
              "nullable": true
            },
            "transmissionName": {
              "type": "string",
              "nullable": true
            },
            "bodyId": {
              "type": "number",
              "nullable": true
            },
            "bodyName": {
              "type": "string",
              "nullable": true
            },
            "gearName": {
              "type": "string",
              "nullable": true
            },
            "gearId": {
              "type": "number",
              "nullable": true
            },
            "fuelRate": {
              "type": "string",
              "nullable": true
            },
            "enginePower": {
              "type": "string",
              "nullable": true
            },
            "engineVolumeName": {
              "type": "string",
              "nullable": true
            },
            "engineVolumeValue": {
              "type": "string",
              "nullable": true
            },
            "fuelType": {
              "type": "string",
              "nullable": true
            },
            "colorId": {
              "type": "number",
              "nullable": true
            },
            "colorName": {
              "type": "string",
              "nullable": true
            },
            "licencePlate": {
              "type": "string",
              "nullable": true
            },
            "isShowBrand": {
              "type": "boolean"
            }
          },
          "required": [
            "vin",
            "brandId",
            "brandName",
            "modelId",
            "modelName",
            "versionId",
            "versionName",
            "dealerCode",
            "yearProd",
            "transmissionId",
            "transmissionName",
            "bodyId",
            "bodyName",
            "gearName",
            "gearId",
            "fuelRate",
            "enginePower",
            "engineVolumeName",
            "engineVolumeValue",
            "fuelType",
            "colorId",
            "colorName",
            "licencePlate",
            "isShowBrand"
          ]
        },
        "ExternalDealerWorkTimeData": {
          "type": "object",
          "properties": {
            "begin": {
              "type": "string",
              "nullable": true
            },
            "end": {
              "type": "string",
              "nullable": true
            },
            "is_day_off": {
              "type": "string",
              "nullable": true
            }
          },
          "required": [
            "begin",
            "end",
            "is_day_off"
          ]
        },
        "ExternalDealerBrand": {
          "type": "object",
          "properties": {
            "id": {
              "type": "number"
            },
            "name": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "name"
          ]
        },
        "ExternalDealerListResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "number",
              "nullable": true
            },
            "code": {
              "type": "string"
            },
            "dealerType": {
              "type": "number",
              "nullable": true
            },
            "name": {
              "type": "string",
              "nullable": true
            },
            "englishName": {
              "type": "string",
              "nullable": true
            },
            "marketingName": {
              "type": "string",
              "nullable": true
            },
            "englishMarketingName": {
              "type": "string",
              "nullable": true
            },
            "address": {
              "type": "string",
              "nullable": true
            },
            "website": {
              "type": "string",
              "nullable": true
            },
            "email": {
              "type": "string",
              "nullable": true
            },
            "phone": {
              "type": "string",
              "nullable": true
            },
            "lat": {
              "type": "number",
              "nullable": true
            },
            "lng": {
              "type": "number",
              "nullable": true
            },
            "workTime": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ExternalDealerWorkTimeData"
              }
            },
            "externalId": {
              "type": "string",
              "nullable": true
            },
            "cityId": {
              "type": "number",
              "nullable": true
            },
            "brands": {
              "nullable": true,
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ExternalDealerBrand"
              }
            }
          },
          "required": [
            "id",
            "code",
            "dealerType",
            "name",
            "englishName",
            "marketingName",
            "englishMarketingName",
            "address",
            "website",
            "email",
            "phone",
            "lat",
            "lng",
            "workTime",
            "externalId",
            "cityId",
            "brands"
          ]
        },
        "ServiceHistoryResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "number"
            },
            "number": {
              "type": "string"
            },
            "dateClose": {
              "type": "string",
              "example": "02.08.2023"
            },
            "mileage": {
              "type": "number",
              "nullable": true
            },
            "serviceName": {
              "type": "string",
              "nullable": true
            },
            "requestReason": {
              "type": "string",
              "nullable": true
            }
          },
          "required": [
            "id",
            "number",
            "dateClose",
            "mileage",
            "serviceName",
            "requestReason"
          ]
        },
        "ServiceHistoryDetailResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "number"
            },
            "number": {
              "type": "string"
            },
            "dateClose": {
              "type": "string",
              "example": "02.08.2023"
            },
            "mileage": {
              "type": "number",
              "nullable": true
            },
            "serviceName": {
              "type": "string",
              "nullable": true
            },
            "requestReason": {
              "type": "string",
              "nullable": true
            },
            "brand": {
              "type": "string",
              "nullable": true
            },
            "model": {
              "type": "string",
              "nullable": true
            },
            "regNumber": {
              "type": "string",
              "nullable": true
            },
            "serviceAddress": {
              "type": "string",
              "nullable": true
            },
            "works": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "spares": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          },
          "required": [
            "id",
            "number",
            "dateClose",
            "mileage",
            "serviceName",
            "requestReason",
            "brand",
            "model",
            "regNumber",
            "serviceAddress",
            "works",
            "spares"
          ]
        },
        "UserPollResponse": {
          "type": "object",
          "properties": {
            "name": {
              "type": "string"
            },
            "url": {
              "type": "string"
            },
            "dateEnd": {
              "format": "date-time",
              "type": "string"
            },
            "completed": {
              "type": "boolean"
            }
          },
          "required": [
            "name",
            "url",
            "dateEnd",
            "completed"
          ]
        },
        "CreateFileDto": {
          "type": "object",
          "properties": {
            "file": {
              "type": "string",
              "format": "binary"
            }
          },
          "required": [
            "file"
          ]
        },
        "UpdResizeFieldsData": {
          "type": "object",
          "properties": {
            "aspectRatio": {
              "type": "string",
              "enum": [
                "square",
                "rectangle"
              ]
            },
            "resizeMode": {
              "type": "string",
              "enum": [
                "contain",
                "cover"
              ]
            },
            "id": {
              "type": "string"
            }
          },
          "required": [
            "id"
          ]
        },
        "UpdResizeFieldsDto": {
          "type": "object",
          "properties": {
            "data": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/UpdResizeFieldsData"
              }
            }
          },
          "required": [
            "data"
          ]
        },
        "GenerationResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "vendorId": {
              "type": "number"
            },
            "name": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "vendorId",
            "name",
            "createdAt",
            "updatedAt"
          ]
        },
        "BrandResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "vendorId": {
              "type": "number"
            },
            "name": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "vendorId",
            "name"
          ]
        },
        "ModelResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "vendorId": {
              "type": "number"
            },
            "name": {
              "type": "string"
            },
            "brand": {
              "$ref": "#/components/schemas/BrandResponse"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "vendorId",
            "name",
            "brand",
            "createdAt",
            "updatedAt"
          ]
        },
        "ExternalModelResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "number"
            },
            "name": {
              "type": "string"
            },
            "brandId": {
              "type": "number"
            }
          },
          "required": [
            "id",
            "name",
            "brandId"
          ]
        },
        "VersionResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "vendorId": {
              "type": "number"
            },
            "name": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "vendorId",
            "name",
            "createdAt",
            "updatedAt"
          ]
        },
        "PublicationTagResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "name"
          ]
        },
        "PublicationResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "publishedAt": {
              "format": "date-time",
              "type": "string"
            },
            "dateStart": {
              "format": "date-time",
              "type": "string"
            },
            "dateEnd": {
              "format": "date-time",
              "type": "string"
            },
            "active": {
              "type": "boolean"
            },
            "previewImage": {
              "$ref": "#/components/schemas/FileResponse"
            },
            "previewText": {
              "type": "string"
            },
            "detailImage": {
              "$ref": "#/components/schemas/FileResponse"
            },
            "detailText": {
              "type": "string"
            },
            "type": {
              "type": "string"
            },
            "tags": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/PublicationTagResponse"
              }
            },
            "buttonLink": {
              "type": "string"
            },
            "buttonText": {
              "type": "string"
            },
            "externalId": {
              "type": "string",
              "nullable": true
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "name",
            "publishedAt",
            "dateStart",
            "dateEnd",
            "active",
            "previewImage",
            "previewText",
            "detailImage",
            "detailText",
            "type",
            "buttonLink",
            "buttonText",
            "externalId",
            "createdAt",
            "updatedAt"
          ]
        },
        "ManualSectionContentResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "body": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "body",
            "createdAt",
            "updatedAt"
          ]
        },
        "ManualSectionResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "title": {
              "type": "string"
            },
            "keywords": {
              "type": "string"
            },
            "subsections": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ManualSectionResponse"
              }
            },
            "content": {
              "$ref": "#/components/schemas/ManualSectionContentResponse"
            },
            "parentId": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "title",
            "keywords",
            "parentId",
            "createdAt",
            "updatedAt"
          ]
        },
        "ManualResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "code": {
              "type": "string"
            },
            "sections": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ManualSectionResponse"
              }
            },
            "file": {
              "nullable": true,
              "type": "object",
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ]
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "name",
            "code",
            "file",
            "createdAt",
            "updatedAt"
          ]
        },
        "AppVersionResponse": {
          "type": "object",
          "properties": {
            "version": {
              "type": "string"
            },
            "isNeedUpdate": {
              "type": "boolean"
            }
          },
          "required": [
            "version",
            "isNeedUpdate"
          ]
        },
        "TechWorkEntitesEnum": {
          "type": "string",
          "enum": [
            "news",
            "community",
            "garage",
            "shop",
            "profile",
            "cars_stock"
          ]
        },
        "TechWorkResponse": {
          "type": "object",
          "properties": {
            "title": {
              "type": "string"
            },
            "subTitle": {
              "type": "string"
            },
            "screens": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/TechWorkEntitesEnum"
              }
            },
            "startDate": {
              "format": "date-time",
              "type": "string"
            },
            "endDate": {
              "format": "date-time",
              "type": "string"
            },
            "isActive": {
              "type": "boolean"
            }
          },
          "required": [
            "title",
            "subTitle",
            "screens",
            "startDate",
            "endDate",
            "isActive"
          ]
        },
        "ContentDataResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "data": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "name",
            "data"
          ]
        },
        "ColorResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "vendorId": {
              "type": "number"
            },
            "name": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "vendorId",
            "name",
            "createdAt",
            "updatedAt"
          ]
        },
        "CarImageResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "tags": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "sort": {
              "type": "number"
            },
            "image": {
              "$ref": "#/components/schemas/ImageResponse"
            },
            "model": {
              "$ref": "#/components/schemas/ModelResponse"
            },
            "version": {
              "$ref": "#/components/schemas/VersionResponse"
            },
            "color": {
              "$ref": "#/components/schemas/ColorResponse"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "tags",
            "sort",
            "createdAt",
            "updatedAt"
          ]
        },
        "StoriesPositionEnum": {
          "type": "string",
          "enum": [
            "mainHeader",
            "mainSpecialOffers",
            "communityHeader",
            "communityFeedHeader",
            "garageHeader",
            "garageMiddle",
            "shopTop",
            "profileHeader",
            "profileMiddle"
          ]
        },
        "BackendTextColorEnum": {
          "type": "string",
          "enum": [
            "primary200",
            "primary300",
            "green200",
            "green400",
            "red100",
            "red200",
            "red300",
            "blue300",
            "gray100",
            "gray200",
            "gray300",
            "gray400",
            "gray500",
            "yellow300",
            "white",
            "black",
            "PrimaryText",
            "SecondaryText",
            "AlternativeText"
          ]
        },
        "StoriesResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "position": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/StoriesPositionEnum"
                }
              ]
            },
            "imageUrl": {
              "type": "string"
            },
            "buttonText": {
              "type": "string"
            },
            "textColor": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/BackendTextColorEnum"
                }
              ]
            },
            "isRead": {
              "type": "boolean"
            }
          },
          "required": [
            "id",
            "name",
            "isRead"
          ]
        },
        "StoryPageResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "title": {
              "type": "string"
            },
            "text": {
              "type": "string"
            },
            "backgroundColor": {
              "type": "string"
            },
            "backgroundImageUrl": {
              "type": "string"
            },
            "animationFile": {
              "type": "string"
            },
            "animationWidth": {
              "type": "number"
            },
            "animationHeight": {
              "type": "number"
            },
            "animationDuration": {
              "type": "number"
            },
            "buttonText": {
              "type": "string"
            },
            "buttonStyle": {
              "type": "string"
            },
            "buttonLink": {
              "type": "string"
            },
            "exitLink": {
              "type": "string"
            },
            "isComments": {
              "type": "boolean"
            },
            "isFeedback": {
              "type": "boolean"
            },
            "priority": {
              "type": "number"
            },
            "duration": {
              "type": "number"
            },
            "reaction": {
              "type": "number"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "isComments",
            "isFeedback",
            "priority",
            "createdAt",
            "updatedAt"
          ]
        },
        "StoryResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "position": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/StoriesPositionEnum"
                }
              ]
            },
            "imageUrl": {
              "type": "string"
            },
            "buttonText": {
              "type": "string"
            },
            "textColor": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/BackendTextColorEnum"
                }
              ]
            },
            "pages": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/StoryPageResponse"
              }
            },
            "history": {
              "type": "object",
              "additionalProperties": false
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "name",
            "pages",
            "createdAt",
            "updatedAt"
          ]
        },
        "SaveHistoryStoryDto": {
          "type": "object",
          "properties": {
            "readStatus": {
              "type": "object",
              "additionalProperties": false
            }
          },
          "required": [
            "readStatus"
          ]
        },
        "SaveCommentStoryPageDto": {
          "type": "object",
          "properties": {
            "comment": {
              "type": "string"
            }
          },
          "required": [
            "comment"
          ]
        },
        "SaveReactionStoryPageDto": {
          "type": "object",
          "properties": {
            "reaction": {
              "type": "number"
            }
          },
          "required": [
            "reaction"
          ]
        },
        "FeedbackDeviceDto": {
          "type": "object",
          "properties": {
            "os": {
              "type": "string"
            },
            "osVersion": {
              "type": "string"
            },
            "apiLevel": {
              "type": "string"
            },
            "phoneModel": {
              "type": "string"
            }
          },
          "required": [
            "os"
          ]
        },
        "AdditionalDataPowerStateDto": {
          "type": "object",
          "properties": {
            "batteryLevel": {
              "type": "number"
            },
            "lowPowerMode": {
              "type": "boolean"
            },
            "batteryState": {
              "type": "string"
            }
          }
        },
        "ProblemAdditionalDataDto": {
          "type": "object",
          "properties": {
            "deviceName": {
              "type": "string"
            },
            "systemVersion": {
              "type": "string"
            },
            "fontScale": {
              "type": "number"
            },
            "freeDiskStorage": {
              "type": "number"
            },
            "uniqueId": {
              "type": "string"
            },
            "version": {
              "type": "string"
            },
            "buildNumber": {
              "type": "string"
            },
            "brand": {
              "type": "string"
            },
            "isLowRamDevice": {
              "type": "boolean"
            },
            "platform": {
              "type": "string"
            },
            "powerState": {
              "$ref": "#/components/schemas/AdditionalDataPowerStateDto"
            }
          }
        },
        "CreateFeedbackFormDto": {
          "type": "object",
          "properties": {
            "isResponse": {
              "type": "boolean"
            },
            "name": {
              "type": "string"
            },
            "email": {
              "type": "string"
            },
            "subject": {
              "type": "string"
            },
            "description": {
              "type": "string"
            },
            "device": {
              "description": "Device data",
              "allOf": [
                {
                  "$ref": "#/components/schemas/FeedbackDeviceDto"
                }
              ]
            },
            "appVersion": {
              "type": "string"
            },
            "additionalData": {
              "$ref": "#/components/schemas/ProblemAdditionalDataDto"
            }
          },
          "required": [
            "email",
            "subject",
            "description",
            "device"
          ]
        },
        "DataUserCarDocsResponse": {
          "type": "object",
          "properties": {
            "vin": {
              "type": "string"
            },
            "firstName": {
              "type": "string"
            },
            "lastName": {
              "type": "string"
            },
            "middleName": {
              "type": "string"
            },
            "phone": {
              "type": "string"
            },
            "email": {
              "type": "string"
            }
          },
          "required": [
            "vin",
            "firstName",
            "lastName",
            "middleName",
            "phone",
            "email"
          ]
        },
        "LeadEntityEnum": {
          "type": "string",
          "enum": [
            "user_car"
          ]
        },
        "LeadTypeEnum": {
          "type": "string",
          "enum": [
            "add_user_car_by_docs"
          ]
        },
        "LeadStatusEnum": {
          "type": "string",
          "enum": [
            "pending",
            "approved",
            "completed",
            "rejected",
            "missed"
          ]
        },
        "LeadResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "externalId": {
              "type": "string",
              "nullable": true
            },
            "requestId": {
              "type": "string"
            },
            "link": {
              "type": "string",
              "nullable": true
            },
            "status": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/LeadStatusEnum"
                }
              ]
            },
            "entity": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/LeadEntityEnum"
                }
              ]
            },
            "type": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/LeadTypeEnum"
                }
              ]
            },
            "comment": {
              "type": "string",
              "nullable": true
            },
            "data": {
              "type": "object",
              "oneOf": [
                {
                  "title": "add_user_car_by_docs",
                  "$ref": "#/components/schemas/DataUserCarDocsResponse"
                }
              ],
              "nullable": true
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "externalId",
            "requestId",
            "link",
            "status",
            "entity",
            "type",
            "comment",
            "data",
            "createdAt",
            "updatedAt"
          ]
        },
        "TestDriveDto": {
          "type": "object",
          "properties": {
            "phone": {
              "type": "string"
            },
            "firstName": {
              "type": "string"
            },
            "lastName": {
              "type": "string"
            },
            "email": {
              "type": "string"
            },
            "modelId": {
              "type": "number"
            },
            "brandId": {
              "type": "number"
            },
            "dealerCode": {
              "type": "string"
            },
            "cityId": {
              "type": "number"
            },
            "date": {
              "type": "string"
            },
            "comment": {
              "type": "string"
            },
            "isProcessPersonalData": {
              "type": "boolean"
            },
            "isConfirmCommunication": {
              "type": "boolean"
            }
          },
          "required": [
            "phone",
            "firstName",
            "lastName",
            "email",
            "modelId",
            "brandId",
            "dealerCode",
            "cityId",
            "date",
            "isProcessPersonalData",
            "isConfirmCommunication"
          ]
        },
        "ServiceRecordScheduleDto": {
          "type": "object",
          "properties": {
            "user_id": {
              "type": "number"
            },
            "from": {
              "type": "string"
            },
            "to": {
              "type": "string"
            }
          },
          "required": [
            "user_id",
            "from",
            "to"
          ]
        },
        "ServiceRecordDto": {
          "type": "object",
          "properties": {
            "vin": {
              "type": "string"
            },
            "phone": {
              "type": "string"
            },
            "firstName": {
              "type": "string"
            },
            "lastName": {
              "type": "string"
            },
            "email": {
              "type": "string"
            },
            "dealerCode": {
              "type": "string"
            },
            "cityId": {
              "type": "number"
            },
            "comment": {
              "type": "string"
            },
            "isProcessPersonalData": {
              "type": "boolean"
            },
            "isConfirmCommunication": {
              "type": "boolean"
            },
            "mileage": {
              "type": "number"
            },
            "licencePlate": {
              "type": "string"
            },
            "schedule": {
              "$ref": "#/components/schemas/ServiceRecordScheduleDto"
            }
          },
          "required": [
            "vin",
            "phone",
            "firstName",
            "lastName",
            "email",
            "dealerCode",
            "cityId",
            "isProcessPersonalData",
            "isConfirmCommunication",
            "schedule"
          ]
        },
        "ContactingManufacturerDto": {
          "type": "object",
          "properties": {
            "requestTypeId": {
              "type": "number"
            },
            "phone": {
              "type": "string"
            },
            "firstName": {
              "type": "string"
            },
            "lastName": {
              "type": "string"
            },
            "email": {
              "type": "string"
            },
            "modelId": {
              "type": "number"
            },
            "brandId": {
              "type": "number"
            },
            "dealerCode": {
              "type": "string"
            },
            "vin": {
              "type": "string"
            },
            "cityId": {
              "type": "number"
            },
            "comment": {
              "type": "string"
            },
            "isProcessPersonalData": {
              "type": "boolean"
            },
            "isConfirmCommunication": {
              "type": "boolean"
            }
          },
          "required": [
            "requestTypeId",
            "phone",
            "firstName",
            "lastName",
            "email",
            "dealerCode",
            "vin",
            "cityId",
            "isProcessPersonalData",
            "isConfirmCommunication"
          ]
        },
        "ContactingManufacturerRequestTypeDto": {
          "type": "object",
          "properties": {
            "name": {
              "type": "string",
              "readOnly": true
            },
            "id": {
              "type": "number",
              "readOnly": true
            }
          },
          "required": [
            "name",
            "id"
          ]
        },
        "ContactingManufacturerRequestDirectionDto": {
          "type": "object",
          "properties": {
            "name": {
              "type": "string",
              "readOnly": true
            },
            "types": {
              "readOnly": true,
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/ContactingManufacturerRequestTypeDto"
              }
            }
          },
          "required": [
            "name",
            "types"
          ]
        },
        "ServiceRecordScheduleResponse": {
          "type": "object",
          "properties": {
            "user_id": {
              "type": "number"
            },
            "from": {
              "type": "string"
            },
            "to": {
              "type": "string"
            }
          },
          "required": [
            "user_id",
            "from",
            "to"
          ]
        },
        "NotificationEntityEnum": {
          "type": "string",
          "enum": [
            "publication",
            "community_post_comment",
            "community_post",
            "bonus_log",
            "user_car"
          ]
        },
        "NotificationPayloadTypeEnum": {
          "type": "string",
          "enum": [
            "csi",
            "ssi",
            "service"
          ]
        },
        "NotificationPayloadResponse": {
          "type": "object",
          "properties": {
            "type": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/NotificationPayloadTypeEnum"
                }
              ]
            },
            "value": {
              "type": "string"
            }
          },
          "required": [
            "type"
          ]
        },
        "NotificationResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "type": {
              "type": "string",
              "enum": [
                "news",
                "profile_update",
                "community_post_status",
                "community_followers",
                "community_post_comments",
                "community_comment_comments",
                "community_post_likes",
                "community_comment_likes",
                "bonuses",
                "contests",
                "community_profile_ban",
                "advertisement",
                "shop",
                "reminder",
                "telematics_message",
                "service",
                "jobs"
              ]
            },
            "isRead": {
              "type": "boolean"
            },
            "title": {
              "type": "string"
            },
            "description": {
              "type": "string"
            },
            "url": {
              "type": "string"
            },
            "entity": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/NotificationEntityEnum"
                }
              ]
            },
            "entityId": {
              "type": "string"
            },
            "payload": {
              "$ref": "#/components/schemas/NotificationPayloadResponse"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "updatedAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "type",
            "isRead",
            "title",
            "description",
            "createdAt",
            "updatedAt"
          ]
        },
        "NotificationTypeEnum": {
          "type": "string",
          "enum": [
            "news",
            "profile_update",
            "community_post_status",
            "community_followers",
            "community_post_comments",
            "community_comment_comments",
            "community_post_likes",
            "community_comment_likes",
            "bonuses",
            "contests",
            "community_profile_ban",
            "advertisement",
            "shop",
            "reminder",
            "telematics_message",
            "service",
            "jobs"
          ]
        },
        "DeleteNotificationsDto": {
          "type": "object",
          "properties": {
            "notificationIds": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          },
          "required": [
            "notificationIds"
          ]
        },
        "PushNotificationDto": {
          "type": "object",
          "properties": {
            "pushToken": {
              "type": "string"
            }
          },
          "required": [
            "pushToken"
          ]
        },
        "BonusLogType": {
          "type": "string",
          "enum": [
            "accrual",
            "hold",
            "remove"
          ]
        },
        "BonusLogOperation": {
          "type": "string",
          "enum": [
            "account_registration",
            "community_registration",
            "add_car",
            "community_post_create",
            "community_post_comment_create",
            "send_feedback",
            "send_nps",
            "invite_user",
            "csi_form",
            "ssi_form",
            "encouragement",
            "shop_order_payment",
            "shop_order_return",
            "booking_car_req",
            "booking_car_req_ref",
            "booking_car_add",
            "booking_car_add_ref",
            "expired_bonuses"
          ]
        },
        "BonusLogEntity": {
          "type": "string",
          "enum": [
            "community_post",
            "community_post_comment",
            "feedback_form",
            "nps_form",
            "user_car",
            "user"
          ]
        },
        "BonusLogResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "amount": {
              "type": "number"
            },
            "type": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/BonusLogType"
                }
              ]
            },
            "operation": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/BonusLogOperation"
                }
              ]
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "entity": {
              "nullable": true,
              "allOf": [
                {
                  "$ref": "#/components/schemas/BonusLogEntity"
                }
              ]
            },
            "entityId": {
              "type": "string",
              "nullable": true
            },
            "description": {
              "type": "string"
            },
            "isUsed": {
              "type": "boolean"
            },
            "isExpired": {
              "type": "boolean"
            },
            "restAmount": {
              "type": "number"
            },
            "expiresAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "amount",
            "type",
            "operation",
            "createdAt",
            "entity",
            "entityId",
            "isUsed",
            "isExpired",
            "restAmount",
            "expiresAt"
          ]
        },
        "BonusUpcomingExpireResponse": {
          "type": "object",
          "properties": {
            "amount": {
              "type": "number"
            },
            "date": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "amount",
            "date"
          ]
        },
        "SetPreviewDto": {
          "type": "object",
          "properties": {
            "previewId": {
              "type": "string"
            }
          },
          "required": [
            "previewId"
          ]
        },
        "CommunityFindResponse": {
          "type": "object",
          "properties": {
            "res": {
              "type": "array",
              "items": {
                "anyOf": [
                  {
                    "$ref": "#/components/schemas/CommunityUserResponse"
                  },
                  {
                    "$ref": "#/components/schemas/CommunityPostResponse"
                  }
                ]
              }
            },
            "isLast": {
              "type": "boolean"
            }
          },
          "required": [
            "res",
            "isLast"
          ]
        },
        "CommunityFindType": {
          "type": "string",
          "enum": [
            "user",
            "post"
          ]
        },
        "CommunityPostTagResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "name"
          ]
        },
        "UserStatuses": {
          "type": "string",
          "enum": [
            "await",
            "active",
            "banned",
            "permanent_banned"
          ]
        },
        "UserRoles": {
          "type": "string",
          "enum": [
            "user",
            "official_account",
            "official_dealer",
            "koc"
          ]
        },
        "CommunityProfileResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "backgroundImage": {
              "$ref": "#/components/schemas/FileResponse"
            },
            "tags": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostTagResponse"
              }
            },
            "mainProfile": {
              "$ref": "#/components/schemas/ProfileResponse"
            },
            "amountFollowers": {
              "type": "number"
            },
            "amountFollowings": {
              "type": "number"
            },
            "isFollowAlways": {
              "type": "boolean"
            },
            "linkId": {
              "type": "string"
            },
            "status": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/UserStatuses"
                }
              ]
            },
            "role": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/UserRoles"
                }
              ]
            }
          },
          "required": [
            "id",
            "name",
            "amountFollowers",
            "amountFollowings",
            "isFollowAlways",
            "linkId",
            "status",
            "role"
          ]
        },
        "CommunityProfileUpdateDto": {
          "type": "object",
          "properties": {
            "tags": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "backgroundImageId": {
              "type": "string",
              "nullable": true
            }
          }
        },
        "CommunityProfileFollowingResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "isFollowAlways": {
              "type": "boolean"
            },
            "status": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/UserStatuses"
                }
              ]
            },
            "role": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/UserRoles"
                }
              ]
            },
            "photo": {
              "oneOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ],
              "nullable": true,
              "type": "object",
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ]
            }
          },
          "required": [
            "id",
            "name",
            "isFollowAlways",
            "status",
            "role"
          ]
        },
        "CommunityProfileFollowingDto": {
          "type": "object",
          "properties": {
            "followId": {
              "type": "string"
            }
          },
          "required": [
            "followId"
          ]
        },
        "CommunityProfileFollowerResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "photo": {
              "oneOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ],
              "nullable": true,
              "type": "object",
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ]
            }
          },
          "required": [
            "id",
            "name"
          ]
        },
        "CommunityProfileFollowerDto": {
          "type": "object",
          "properties": {
            "followerId": {
              "type": "string"
            }
          },
          "required": [
            "followerId"
          ]
        },
        "CommunityProfileReportDto": {
          "type": "object",
          "properties": {
            "reasonId": {
              "type": "string"
            },
            "description": {
              "type": "string"
            }
          },
          "required": [
            "reasonId"
          ]
        },
        "CommunityUserResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string",
              "nullable": true
            },
            "photo": {
              "oneOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ],
              "nullable": true,
              "type": "object",
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ]
            },
            "amountFollowers": {
              "type": "number"
            },
            "amountFollowings": {
              "type": "number"
            },
            "backgroundImage": {
              "$ref": "#/components/schemas/FileResponse"
            },
            "isFollow": {
              "type": "boolean"
            },
            "isFollowAlways": {
              "type": "boolean"
            },
            "linkId": {
              "type": "string"
            },
            "isBlocked": {
              "type": "boolean"
            },
            "isBlocking": {
              "type": "boolean"
            },
            "role": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/UserRoles"
                }
              ]
            },
            "aboutMe": {
              "type": "string"
            },
            "nickname": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "name",
            "amountFollowers",
            "amountFollowings",
            "isFollow",
            "isFollowAlways",
            "linkId",
            "role",
            "nickname"
          ]
        },
        "CommunityPostStatuses": {
          "type": "string",
          "enum": [
            "await",
            "canceled",
            "approved",
            "await_approved"
          ]
        },
        "CommunityUserMentionResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "nickname": {
              "type": "string"
            }
          },
          "required": [
            "id",
            "nickname"
          ]
        },
        "CommunityRepostResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "text": {
              "type": "string"
            },
            "media": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FileResponse"
              }
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "user": {
              "$ref": "#/components/schemas/CommunityUserResponse"
            },
            "isDeleted": {
              "type": "boolean"
            }
          },
          "required": [
            "id",
            "createdAt",
            "user",
            "isDeleted"
          ]
        },
        "CommunityPostProfileResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "text": {
              "type": "string"
            },
            "tags": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostTagResponse"
              }
            },
            "media": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FileResponse"
              }
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "user": {
              "$ref": "#/components/schemas/CommunityUserResponse"
            },
            "status": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/CommunityPostStatuses"
                }
              ]
            },
            "isAttached": {
              "type": "boolean"
            },
            "isAdvertising": {
              "type": "boolean"
            },
            "hashtags": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "mentionsUsers": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityUserMentionResponse"
              }
            },
            "parentId": {
              "type": "string"
            },
            "parent": {
              "$ref": "#/components/schemas/CommunityRepostResponse"
            }
          },
          "required": [
            "id",
            "createdAt",
            "user",
            "status",
            "isAttached",
            "isAdvertising"
          ]
        },
        "CommunityPostCreateDto": {
          "type": "object",
          "properties": {
            "text": {
              "type": "string"
            },
            "tagIds": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "imageIds": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "isAttached": {
              "type": "boolean"
            },
            "isAdvertising": {
              "type": "boolean"
            }
          },
          "required": [
            "tagIds"
          ]
        },
        "CommunityPostLikeUsersResponse": {
          "type": "object",
          "properties": {
            "userId": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "photo": {
              "oneOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ],
              "nullable": true,
              "type": "object",
              "allOf": [
                {
                  "$ref": "#/components/schemas/FileResponse"
                }
              ]
            },
            "role": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/UserRoles"
                }
              ]
            }
          },
          "required": [
            "userId",
            "name",
            "role"
          ]
        },
        "CommunityPostResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "text": {
              "type": "string"
            },
            "tags": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostTagResponse"
              }
            },
            "media": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FileResponse"
              }
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            },
            "amountLikes": {
              "type": "number"
            },
            "amountComments": {
              "type": "number"
            },
            "isLike": {
              "type": "boolean"
            },
            "user": {
              "$ref": "#/components/schemas/CommunityUserResponse"
            },
            "isFollow": {
              "type": "boolean"
            },
            "status": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/CommunityPostStatuses"
                }
              ]
            },
            "likeUsers": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityPostLikeUsersResponse"
              }
            },
            "isAttached": {
              "type": "boolean"
            },
            "isAdvertising": {
              "type": "boolean"
            },
            "isAdvertisingViewed": {
              "type": "boolean"
            },
            "hashtags": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "mentionsUsers": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/CommunityUserMentionResponse"
              }
            },
            "parentId": {
              "type": "string"
            },
            "parent": {
              "$ref": "#/components/schemas/CommunityRepostResponse"
            }
          },
          "required": [
            "id",
            "createdAt",
            "amountLikes",
            "amountComments",
            "isLike",
            "user",
            "isFollow",
            "status",
            "isAttached",
            "isAdvertising"
          ]
        },
        "CommunityPostUpdateDto": {
          "type": "object",
          "properties": {
            "text": {
              "type": "string"
            },
            "tagIds": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "imageIds": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "isAttached": {
              "type": "boolean"
            },
            "isAdvertising": {
              "type": "boolean"
            }
          }
        },
        "CommunityReportReasons": {
          "type": "string",
          "enum": [
            "spam",
            "scam",
            "insult",
            "inappropriate_content"
          ]
        },
        "CommunityPostReportDto": {
          "type": "object",
          "properties": {
            "reason": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/CommunityReportReasons"
                }
              ]
            }
          },
          "required": [
            "reason"
          ]
        },
        "CommunityPostCommentCreateDto": {
          "type": "object",
          "properties": {
            "comment": {
              "type": "string"
            },
            "imageIds": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "parentId": {
              "type": "string"
            }
          },
          "required": [
            "comment",
            "imageIds"
          ]
        },
        "CommunityPostCommentMarks": {
          "type": "string",
          "enum": [
            "like",
            "dislike"
          ]
        },
        "CommunityPostCommentResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "user": {
              "$ref": "#/components/schemas/CommunityUserResponse"
            },
            "comment": {
              "type": "string"
            },
            "isDeleted": {
              "type": "boolean"
            },
            "images": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/FileResponse"
              }
            },
            "mark": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/CommunityPostCommentMarks"
                }
              ]
            },
            "amountLikes": {
              "type": "number"
            },
            "amountDislikes": {
              "type": "number"
            },
            "amountComments": {
              "type": "number"
            },
            "postId": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "isDeleted"
          ]
        },
        "CommunityPostsCountResponse": {
          "type": "object",
          "properties": {
            "count": {
              "type": "number"
            }
          },
          "required": [
            "count"
          ]
        },
        "CommunityPostCommentReportDto": {
          "type": "object",
          "properties": {
            "reason": {
              "allOf": [
                {
                  "$ref": "#/components/schemas/CommunityReportReasons"
                }
              ]
            }
          },
          "required": [
            "reason"
          ]
        },
        "CommunityProfileReportReasonResponse": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string"
            },
            "name": {
              "type": "string"
            },
            "createdAt": {
              "format": "date-time",
              "type": "string"
            }
          },
          "required": [
            "id",
            "name",
            "createdAt"
          ]
        },
        "CommunityRepostCreateDto": {
          "type": "object",
          "properties": {
            "text": {
              "type": "string"
            },
            "parentId": {
              "type": "string"
            }
          },
          "required": [
            "parentId"
          ]
        },
        "CommunityRepostUpdateDto": {
          "type": "object",
          "properties": {
            "text": {
              "type": "string"
            }
          }
        },
        "PaginateMetaResponse": {
          "type": "object",
          "properties": {
            "isLast": {
              "type": "boolean"
            },
            "take": {
              "type": "number"
            },
            "skip": {
              "type": "number"
            }
          },
          "required": [
            "isLast",
            "take",
            "skip"
          ]
        },
        "PaginateMetaInfotechResponse": {
          "type": "object",
          "properties": {
            "totalCount": {
              "type": "number"
            },
            "pageCount": {
              "type": "number"
            },
            "currentPage": {
              "type": "number"
            },
            "perPage": {
              "type": "number"
            }
          },
          "required": [
            "totalCount",
            "pageCount",
            "currentPage",
            "perPage"
          ]
        }
      }
    }
  },
  "customOptions": {
    "defaultModelsExpandDepth": 0
  }
};
  url = options.swaggerUrl || url
  let urls = options.swaggerUrls
  let customOptions = options.customOptions
  let spec1 = options.swaggerDoc
  let swaggerOptions = {
    spec: spec1,
    url: url,
    urls: urls,
    dom_id: '#swagger-ui',
    deepLinking: true,
    presets: [
      SwaggerUIBundle.presets.apis,
      SwaggerUIStandalonePreset
    ],
    plugins: [
      SwaggerUIBundle.plugins.DownloadUrl
    ],
    layout: "StandaloneLayout"
  }
  for (let attrname in customOptions) {
    swaggerOptions[attrname] = customOptions[attrname];
  }
  let ui = SwaggerUIBundle(swaggerOptions)

  if (customOptions.initOAuth) {
    ui.initOAuth(customOptions.initOAuth)
  }

  if (customOptions.authAction) {
    ui.authActions.authorize(customOptions.authAction)
  }
  
  window.ui = ui
}
