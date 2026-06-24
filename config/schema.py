# GraphQL Login Mutation based on your schema
LOGIN_MUTATION = """
mutation Login($email: String!, $password: String, $loginService: String, $token: String, $deviceToken: String) {
  login(input: {
    email: $email
    password: $password
    loginService: $loginService
    token: $token
    deviceToken: $deviceToken
  }) {
    clientMutationId
    # Add your response fields here, for example:
    # user {
    #   id
    #   email
    # }
    # token
  }
}
"""