// backend/services/auth-service/src/validators/auth.validator.js
const Joi = require('joi');

const registerSchema = Joi.object({
  username: Joi.string().min(3).max(50).required(),
  email: Joi.string().email().required(),
  password: Joi.string().min(8).max(100).pattern(
    /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/
  ).required(),
  user_type: Joi.string().valid('teacher', 'parent').required(),
  phone: Joi.string().pattern(/^[0-9+\-]*$/).optional()
});

const loginSchema = Joi.object({
  username: Joi.string().required(),
  password: Joi.string().required()
});

function validateRegister(req, res, next) {
  const { error, value } = registerSchema.validate(req.body);
  if (error) {
    return res.status(400).json({
      success: false,
      error: {
        code: 'VALIDATION_ERROR',
        message: error.details[0].message
      }
    });
  }
  req.validatedData = value;
  next();
}

function validateLogin(req, res, next) {
  const { error, value } = loginSchema.validate(req.body);
  if (error) {
    return res.status(400).json({
      success: false,
      error: {
        code: 'VALIDATION_ERROR',
        message: error.details[0].message
      }
    });
  }
  req.validatedData = value;
  next();
}

module.exports = { validateRegister, validateLogin };
